# -*- coding: utf-8 -*-
"""FP32 vs INT8 ONNX quantization audit for the updated BioDINO-Edge cascade:
  Tier-1: Calibrated Mahalanobis (384-D DINOv2, s_cal = 0.043776) + beta_h = 0.70 + nohf gate (tau = 0.90)
  Tier-2: Split-Backbone Fisher Transductive (512-D BioCLIP + 384-D DINOv2, s_split = 0.02) + beta_h = 0.70

Side-by-side comparison vs Static Blend, Fisher 896-D Transductive, and Cascaded Cosine (tau=0.35)
using cached or freshly extracted ONNX CPUExecutionProvider embeddings.

Usage:
    .\\.venv\\Scripts\\python.exe -u experiments\\quantization_accuracy\\run_split_mahal_quantization.py --datasets pd
    .\\.venv\\Scripts\\python.exe -u experiments\\quantization_accuracy\\run_split_mahal_quantization.py --datasets all
"""

import argparse
import csv
import json
import random
import sys
import time
from pathlib import Path

import numpy as np
import open_clip
import torch
import torch.nn.functional as F
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RERUN = ROOT / "experiments" / "paper_rerun"
for _p in (str(ROOT), str(HERE), str(RERUN), str(ROOT / "pipeline")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import run_quantization_accuracy as R  # noqa: E402
import run_plantdoc_5way_quantization as Q5  # noqa: E402
from pipeline.data_engine import load_plantvillage  # noqa: E402
from pipeline.taxonomic_prompts import (  # noqa: E402
    PLANTDOC_TAXONOMIC_PROMPTS as PD_PROMPTS,
    PLANTVILLAGE_TAXONOMIC_PROMPTS as PV_PROMPTS,
)
from run_cascade_b070_matched import PD_HEALTHY_NAMES, eval_episode, species_of  # noqa: E402
from run_plantdoc_5way_11way import summarize_episodes  # noqa: E402

OUT_DIR = HERE / "results"
CACHE_DIR = OUT_DIR / "onnx_feature_cache"
CONFIGS = ("static_blend", "fisher896_tr", "casc_cos_to_896", "split_tr_b070", "casc_b070_t090_nohf")


def build_text_protos(classes, prompts):
    model, _, _ = open_clip.create_model_and_transforms("hf-hub:imageomics/bioclip")
    tok_fn = open_clip.get_tokenizer("hf-hub:imageomics/bioclip")
    out = []
    with torch.no_grad():
        for c in classes:
            f = F.normalize(model.encode_text(tok_fn(prompts[c])), dim=-1)
            out.append(F.normalize(f.mean(dim=0), dim=-1))
    return torch.stack(out)


def extract_or_load_onnx(tag, precision, sup, qry, dino_tf, bioclip_tf, dino_aug, bio_aug, no_cache=False):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cp = CACHE_DIR / f"{tag}_{precision}.npz"
    if cp.exists() and not no_cache:
        d = np.load(cp)
        print(f"  [cache] loaded {cp.name}", flush=True)
        return d["sd"], d["sb"], d["s_y"], d["qd"], d["qb"], d["q_y"]

    sessions = R.build_sessions(precision)
    t0 = time.time()
    # Reuse Q5.extract_features (uses SEED=42 + 10_000 + i per image)
    sd, sb, s_y, qd, qb, q_y = Q5.extract_features(
        sessions, sup, qry, dino_tf, bioclip_tf, dino_aug, bio_aug
    )
    dt = round(time.time() - t0, 1)
    np.savez_compressed(cp, sd=sd, sb=sb, s_y=s_y, qd=qd, qb=qb, q_y=q_y, seconds=np.array([dt]))
    print(f"  [onnx] extracted & cached {cp.name} in {dt}s", flush=True)
    return sd, sb, s_y, qd, qb, q_y


def summarize_delta(fp_dict, i8_dict):
    fp_src = fp_dict.get("summary", fp_dict)
    i8_src = i8_dict.get("summary", i8_dict)
    out = {}
    for cfg in CONFIGS:
        # Both single-run dicts (acc/fnr floats) and multi-episode dicts (acc:{mean:...}) are supported.
        fa = fp_src[cfg]["acc"]["mean"] if isinstance(fp_src[cfg]["acc"], dict) else fp_src[cfg]["acc"]
        ia = i8_src[cfg]["acc"]["mean"] if isinstance(i8_src[cfg]["acc"], dict) else i8_src[cfg]["acc"]
        ff = fp_src[cfg]["fnr"]["mean"] if isinstance(fp_src[cfg]["fnr"], dict) else fp_src[cfg]["fnr"]
        ifn = i8_src[cfg]["fnr"]["mean"] if isinstance(i8_src[cfg]["fnr"], dict) else i8_src[cfg]["fnr"]
        out[cfg] = {"delta_acc_pp": ia - fa, "delta_fnr_pp": ifn - ff}
    return out


def eval_plantdoc(dino_tf, bioclip_tf, dino_aug, bio_aug, no_cache=False):
    sup, qry, classes = Q5.load_from_manifest(Q5.MANIFEST, Q5.PD_ROOT, Q5.K_SHOT, Q5.SEED)
    C = len(classes)
    text_protos = build_text_protos(classes, PD_PROMPTS)

    rows = list(csv.DictReader(open(Q5.MANIFEST, encoding="utf-8")))
    tr_md5s = {r["md5"] for r in rows if r["split"] == "train"}
    dup_rels = {r["relative_path"].replace("\\", "/") for r in rows if r["split"] == "test" and r["md5"] in tr_md5s}
    clean_mask = np.array(
        [str(Path(p).relative_to(Q5.PD_ROOT)).replace("\\", "/") not in dup_rels for p, _ in qry], dtype=bool
    )
    h_27 = [i for i, c in enumerate(classes) if c in PD_HEALTHY_NAMES]
    sp_27 = np.array([species_of(c) for c in classes])

    out = {"pd_5way_fixed": {}, "pd_27way_252": {}, "pd_27way_246": {}}
    for prec in ("fp32", "int8"):
        print(f"[PD] precision={prec}", flush=True)
        sd, sb, s_y, qd, qb, q_y = extract_or_load_onnx(
            "plantdoc_seed42", prec, sup, qry, dino_tf, bioclip_tf, dino_aug, bio_aug, no_cache
        )
        # 1) 27-way (252 & 246 deduplicated)
        sb_27 = torch.tensor(sb.reshape(-1, 512), dtype=torch.float32)
        sd_27 = torch.tensor(sd.reshape(-1, 384), dtype=torch.float32)
        sy_27 = torch.repeat_interleave(torch.tensor(s_y, dtype=torch.long), Q5.N_VIEWS)
        qb_t, qd_t = torch.tensor(qb, dtype=torch.float32), torch.tensor(qd, dtype=torch.float32)
        r252 = eval_episode(sb_27, sd_27, sy_27, qb_t, qd_t, q_y, text_protos, C, h_27, sp_27, 1, 2, None)
        r246 = eval_episode(
            sb_27, sd_27, sy_27, qb_t[clean_mask], qd_t[clean_mask], q_y[clean_mask],
            text_protos, C, h_27, sp_27, 1, 2, None,
        )
        out["pd_27way_252"][prec] = {k: r252[k] for k in CONFIGS}
        out["pd_27way_246"][prec] = {k: r246[k] for k in CONFIGS}

        # 2) 5-way 5-shot (50 fixed-pool episodes matching run_plantdoc_5way_quantization.py)
        tr_idx_c = [np.where(s_y == c)[0].tolist() for c in range(C)]
        rng_pool = random.Random(Q5.SEED)
        si_fixed = []
        for c in range(C):
            sh = tr_idx_c[c].copy()
            rng_pool.shuffle(sh)
            si_fixed.extend(sh[:Q5.K_SHOT])
        si_fixed = np.array(si_fixed)
        rng_ep = random.Random(Q5.SEED)
        recs = []
        for _ in range(Q5.N_EPISODES):
            samp = rng_ep.sample(range(C), Q5.N_WAY)
            cmap = {o: l for l, o in enumerate(samp)}
            sub_c = [classes[o] for o in samp]
            sub_h = [i for i, c in enumerate(sub_c) if c in PD_HEALTHY_NAMES]
            sub_sp = np.array([species_of(c) for c in sub_c])
            qi = np.concatenate([np.where(q_y == o)[0] for o in samp])
            qy = np.array([cmap[v] for v in q_y[qi]], dtype=np.int64)
            idx = si_fixed[np.isin(s_y[si_fixed], samp)]
            labels = np.array([cmap[int(v)] for v in s_y[idx]], dtype=np.int64)
            sb_ep = torch.tensor(sb[idx].reshape(-1, 512), dtype=torch.float32)
            sd_ep = torch.tensor(sd[idx].reshape(-1, 384), dtype=torch.float32)
            sy_ep = torch.repeat_interleave(torch.tensor(labels, dtype=torch.long), Q5.N_VIEWS)
            ep_res = eval_episode(
                sb_ep, sd_ep, sy_ep, qb_t[qi], qd_t[qi], qy,
                text_protos[samp], Q5.N_WAY, sub_h, sub_sp, 1, 2, None,
            )
            recs.append({k: ep_res[k] for k in CONFIGS})
        out["pd_5way_fixed"][prec] = summarize_episodes(recs)

    for split_k in ("pd_5way_fixed", "pd_27way_252", "pd_27way_246"):
        out[split_k]["delta_int8_minus_fp32_pp"] = summarize_delta(out[split_k]["fp32"], out[split_k]["int8"])
    return out


def eval_plantvillage(dino_tf, bioclip_tf, dino_aug, bio_aug, no_cache=False):
    sup, qry, classes, _ = load_plantvillage(ROOT / "plantvillage", k_shot=5, seed=42)
    C = len(classes)
    text_protos = build_text_protos(classes, PV_PROMPTS)
    h_idx = [i for i, c in enumerate(classes) if "healthy" in c.lower()]
    sp_arr = np.array([c.split("___")[0].lower() for c in classes])

    out = {"pv_11way_canonical": {}}
    for prec in ("fp32", "int8"):
        print(f"[PV] precision={prec}", flush=True)
        sd, sb, s_y, qd, qb, q_y = extract_or_load_onnx(
            "plantvillage_seed42", prec, sup, qry, dino_tf, bioclip_tf, dino_aug, bio_aug, no_cache
        )
        sb_t = torch.tensor(sb.reshape(-1, 512), dtype=torch.float32)
        sd_t = torch.tensor(sd.reshape(-1, 384), dtype=torch.float32)
        sy_t = torch.repeat_interleave(torch.tensor(s_y, dtype=torch.long), Q5.N_VIEWS)
        r = eval_episode(
            sb_t, sd_t, sy_t, torch.tensor(qb, dtype=torch.float32), torch.tensor(qd, dtype=torch.float32),
            q_y, text_protos, C, h_idx, sp_arr, 3, 20, 0.70,
        )
        out["pv_11way_canonical"][prec] = {k: r[k] for k in CONFIGS}
    out["pv_11way_canonical"]["delta_int8_minus_fp32_pp"] = summarize_delta(
        out["pv_11way_canonical"]["fp32"], out["pv_11way_canonical"]["int8"]
    )
    return out


def print_summary(payload):
    for section, sdict in payload.items():
        if not isinstance(sdict, dict) or "fp32" not in sdict:
            continue
        fp_src = sdict["fp32"].get("summary", sdict["fp32"])
        i8_src = sdict["int8"].get("summary", sdict["int8"])
        print(f"\n=== {section} ===")
        for cfg in CONFIGS:
            f, i, d = fp_src[cfg], i8_src[cfg], sdict["delta_int8_minus_fp32_pp"][cfg]
            fa = f["acc"]["mean"] if isinstance(f["acc"], dict) else f["acc"]
            ia = i["acc"]["mean"] if isinstance(i["acc"], dict) else i["acc"]
            ff = f["fnr"]["mean"] if isinstance(f["fnr"], dict) else f["fnr"]
            ifn = i["fnr"]["mean"] if isinstance(i["fnr"], dict) else i["fnr"]
            fe = i["fast_exit_pct"]["mean"] if isinstance(i["fast_exit_pct"], dict) else i["fast_exit_pct"]
            print(
                f"  {cfg:<20s} | FP32 {fa:6.2f}% (FNR {ff:5.2f}%) | INT8 {ia:6.2f}% (FNR {ifn:5.2f}%) | "
                f"dAcc {d['delta_acc_pp']:+.2f}pp dFNR {d['delta_fnr_pp']:+.2f}pp | exit {fe:5.1f}%"
            )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", default=["pd"], choices=["pd", "pv", "all"])
    ap.add_argument("--no-cache", action="store_true")
    args = ap.parse_args()

    want = {"pd", "pv"} if "all" in args.datasets else set(args.datasets)
    t0 = time.time()
    dino_tf, bioclip_tf, dino_cfg = R.build_transforms()
    dino_aug = R.aug_pipeline(dino_cfg["mean"], dino_cfg["std"])
    bio_aug = R.aug_pipeline(*R.norm_stats(bioclip_tf))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "quantization_split_mahal_b070_2026-12-05.json"
    payload = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
    payload["date"] = "2026-12-05"
    payload["method"] = "Mahal_cal T1 + Split-Fisher T2 + beta_h=0.70 + tau=0.90 + nohf"

    if "pd" in want:
        payload.update(eval_plantdoc(dino_tf, bioclip_tf, dino_aug, bio_aug, args.no_cache))
    if "pv" in want:
        payload.update(eval_plantvillage(dino_tf, bioclip_tf, dino_aug, bio_aug, args.no_cache))

    payload["runtime_s"] = round(time.time() - t0, 1)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print_summary(payload)
    print(f"\n[OK] Saved {out_path} in {payload['runtime_s']}s", flush=True)


if __name__ == "__main__":
    main()
