# -*- coding: utf-8 -*-
"""
Strict protocol-matched comparison of:
  - Static Blend (0.65 BioCLIP + 0.35 DINOv2 cosine)
  - Tier-1 Cosine vs Tier-1 Mahalanobis Full (raw s=1.0 & PV-calibrated s=0.0438)
  - Tier-2 Fisher 896-D Transductive (current paper) vs Split-Backbone Fisher Transductive
  - Full Cascades into both Tier-2 heads (including matched-tau for calibrated T1 Mahal)
  - Bayesian healthy cost factor beta_h in {1.00, 0.85, 0.70}

Evaluated strictly within each protocol (identical splits, seeds, views, w_sup, max_anc, conf_th):
  P1. PlantDoc 5-way 5-shot (8-view, 50 ep, Fixed seed-42 & Fresh draw, w_sup=1, max_anc=2, conf_th=None)
  P2. PlantDoc 27-way 5-shot (8-view, 30 seeds, 252 & 246 clean queries, w_sup=1, max_anc=2, conf_th=None)
  P3. PlantVillage 11-class 5-shot (deployed 8-view, 30 ep, 9,330 queries, w_sup=3, max_anc=20, conf_th=0.70)

Output: experiments/paper_rerun/results/protocol_matched_mahal_split_2026-12-05.json
"""

import csv
import json
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(HERE), str(ROOT), str(ROOT / "pipeline")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from pipeline.biodino_edge_pipeline import load_backbones  # noqa: E402
from pipeline.core_math import (  # noqa: E402
    calculate_shannon_confidence,
    compute_class_prototypes,
    compute_fisher_ensemble_probs,
    fit_fisher_lda,
    fit_mahalanobis,
    refine_transductive,
    score_mahalanobis,
)
from pipeline.data_engine import build_augmentation_pipeline, extract_norm_stats  # noqa: E402
from run_plantdoc_27way_30seed_and_cropguided import (  # noqa: E402
    K_SHOT,
    MANIFEST_CSV,
    N_SEEDS,
    N_VIEWS,
    PD_CACHE,
    PD_HEALTHY_NAMES,
    PV_CACHE,
    SCALE,
    SEED,
    TAU,
    W_BASE,
    W_LDA,
    W_TEXT,
    eval_metrics,
    paired_stats,
    species_of,
)
from run_plantdoc_5way_50ep_comparison import summarize_episodes  # noqa: E402

OUT_PATH = HERE / "results" / "protocol_matched_mahal_split_2026-12-05.json"
PV_T_CAL = 22.843758816231386  # NLL-fitted on PV ep0 50% cal split in earlier audit
S_CAL = 1.0 / PV_T_CAL         # ~0.043776


def apply_beta(probs: np.ndarray, h_idx: List[int], beta_h: float) -> np.ndarray:
    if len(h_idx) == 0 or beta_h == 1.0:
        return probs
    adj = probs.copy()
    adj[:, h_idx] *= beta_h
    adj /= np.maximum(adj.sum(axis=-1, keepdims=True), 1e-12)
    return adj


def eval_all_on_episode(
    s_bio: torch.Tensor,
    s_dino: torch.Tensor,
    s_y: torch.Tensor,
    q_bio: torch.Tensor,
    q_dino: torch.Tensor,
    q_y: np.ndarray,
    text_protos: torch.Tensor,
    n_classes: int,
    healthy_idx: List[int],
    species_arr: np.ndarray,
    w_sup: int,
    max_anc: int,
    conf_th: Optional[float],
    s_split: float = S_CAL,
) -> Dict[str, Dict]:
    """Evaluates all candidate methods on one identical episode."""
    sy_np = s_y.numpy()
    sb_np = s_bio.numpy()
    sd_np = s_dino.numpy()
    qb_np = q_bio.numpy()
    qd_np = q_dino.numpy()
    priors = np.full(n_classes, 1.0 / float(n_classes), dtype=np.float64)

    # Prototypes & Static Blend
    dp = compute_class_prototypes(s_dino, s_y, n_classes)
    bp = F.normalize((1.0 - W_TEXT) * compute_class_prototypes(s_bio, s_y, n_classes) + W_TEXT * text_protos, dim=-1)
    dl = SCALE * (q_dino @ dp.t())
    bl = SCALE * (q_bio @ bp.t())
    sb_prob = F.softmax(W_BASE * bl + (1.0 - W_BASE) * dl, dim=-1).numpy()

    # Tier-1 Cosine
    t1_cos_prob = F.softmax(dl, dim=-1).numpy()
    t1_cos_conf = calculate_shannon_confidence(torch.from_numpy(t1_cos_prob), n_classes).numpy()

    # Tier-1 Mahalanobis Full (fit once on 384-D)
    m_dino = fit_mahalanobis(sd_np, sy_np, n_classes, covariance="full", priors=priors)
    ml_raw = score_mahalanobis(m_dino, qd_np, logit_scale=1.0)
    t1_mahal_raw_p = F.softmax(torch.from_numpy(ml_raw).float(), dim=-1).numpy()
    t1_mahal_raw_c = calculate_shannon_confidence(torch.from_numpy(t1_mahal_raw_p), n_classes).numpy()

    t1_mahal_cal_p = F.softmax(torch.from_numpy(ml_raw * S_CAL).float(), dim=-1).numpy()
    t1_mahal_cal_c = calculate_shannon_confidence(torch.from_numpy(t1_mahal_cal_p), n_classes).numpy()

    # Tier-2 Joint Fisher 896-D (current paper)
    sj = np.concatenate([sb_np, sd_np], axis=-1)
    qj = torch.cat([q_bio, q_dino], dim=-1)
    W896, b896, _ = fit_fisher_lda(sj, sy_np, device="cpu")
    ind896_p, _, txt_p = compute_fisher_ensemble_probs(
        fisher_weights=W896, fisher_biases=b896, joint_features=qj,
        bioclip_features=q_bio, text_prototypes=text_protos,
        scale=SCALE, w_lda=W_LDA, device="cpu",
    )
    _, tr896_p_t, _ = refine_transductive(
        support_features=sj, support_labels=sy_np, query_features=qj,
        initial_preds=ind896_p.argmax(-1).numpy(), confidences=ind896_p.max(-1).values,
        text_prob=txt_p, n_classes=n_classes, support_weight=w_sup,
        max_anchors=max_anc, conf_threshold=conf_th, device="cpu", w_lda=W_LDA,
    )
    tr896_p = tr896_p_t.numpy()
    txt_p_np = txt_p.numpy()

    # Tier-2 Split-Backbone Fisher (512-D Bio + 384-D DINO, reusing m_dino)
    m_bio = fit_mahalanobis(sb_np, sy_np, n_classes, covariance="full", priors=priors)
    lb_raw = score_mahalanobis(m_bio, qb_np, logit_scale=1.0)
    pb_ind = F.softmax(torch.from_numpy(lb_raw * s_split).float(), dim=-1).numpy()
    pd_ind = F.softmax(torch.from_numpy(ml_raw * s_split).float(), dim=-1).numpy()
    split_ind_p = W_LDA * (0.65 * pb_ind + 0.35 * pd_ind) + (1.0 - W_LDA) * txt_p_np

    init_pr = split_ind_p.argmax(-1)
    init_cf = torch.from_numpy(split_ind_p.max(-1))
    sb_l, sd_l, sy_l = [sb_np] * w_sup, [sd_np] * w_sup, [sy_np] * w_sup
    for c in range(n_classes):
        cm = (init_pr == c)
        if not np.any(cm):
            continue
        idx_c = np.where(cm)[0]
        cf_c = init_cf[idx_c]
        if conf_th is not None:
            hm = cf_c >= conf_th
            if hm.sum() == 0:
                continue
            idx_c = idx_c[hm.numpy()]
            cf_c = cf_c[hm]
        k_a = min(max_anc, len(idx_c))
        if k_a > 0:
            best = idx_c[torch.topk(cf_c, k_a).indices.numpy()]
            sb_l.append(qb_np[best])
            sd_l.append(qd_np[best])
            sy_l.append(np.full(k_a, c))
    sb_c, sd_c, sy_c = np.concatenate(sb_l), np.concatenate(sd_l), np.concatenate(sy_l)
    mb_t = fit_mahalanobis(sb_c, sy_c, n_classes, covariance="full", priors=priors)
    md_t = fit_mahalanobis(sd_c, sy_c, n_classes, covariance="full", priors=priors)
    pb_tr = F.softmax(torch.from_numpy(score_mahalanobis(mb_t, qb_np, s_split)).float(), dim=-1).numpy()
    pd_tr = F.softmax(torch.from_numpy(score_mahalanobis(md_t, qd_np, s_split)).float(), dim=-1).numpy()
    split_tr_p = W_LDA * (0.65 * pb_tr + 0.35 * pd_tr) + (1.0 - W_LDA) * txt_p_np

    def make_casc(t1_p, t1_c, t2_p, tau_v):
        fast = t1_c >= tau_v
        cp = t2_p.copy()
        cp[fast] = t1_p[fast]
        return cp, float(100.0 * fast.mean())

    probs_dict = {
        "static_blend": (sb_prob, None),
        "tier1_cosine": (t1_cos_prob, None),
        "tier1_mahal_raw": (t1_mahal_raw_p, None),
        "tier1_mahal_cal": (t1_mahal_cal_p, None),
        "fisher896_tr_b100": (tr896_p, None),
        "fisher896_tr_b085": (apply_beta(tr896_p, healthy_idx, 0.85), None),
        "fisher896_tr_b070": (apply_beta(tr896_p, healthy_idx, 0.70), None),
        "split_fisher_tr_b100": (split_tr_p, None),
        "split_fisher_tr_b085": (apply_beta(split_tr_p, healthy_idx, 0.85), None),
        "split_fisher_tr_b070": (apply_beta(split_tr_p, healthy_idx, 0.70), None),
        "casc_cos_to_896": make_casc(t1_cos_prob, t1_cos_conf, tr896_p, TAU),
        "casc_mahal_raw_to_896_t035": make_casc(t1_mahal_raw_p, t1_mahal_raw_c, tr896_p, TAU),
        "casc_mahal_cal_to_896_t035": make_casc(t1_mahal_cal_p, t1_mahal_cal_c, tr896_p, TAU),
        "casc_mahal_cal_to_896_t085": make_casc(t1_mahal_cal_p, t1_mahal_cal_c, tr896_p, 0.85),
        "casc_mahal_cal_to_split_t085": make_casc(t1_mahal_cal_p, t1_mahal_cal_c, split_tr_p, 0.85),
        "casc_mahal_cal_to_split_b070_t085": make_casc(
            t1_mahal_cal_p, t1_mahal_cal_c, apply_beta(split_tr_p, healthy_idx, 0.70), 0.85
        ),
    }

    out = {}
    for name, (pb, fe) in probs_dict.items():
        m = eval_metrics(pb.argmax(axis=-1), pb, q_y, healthy_idx, species_arr, n_classes)
        if fe is not None:
            m["fast_exit_pct"] = fe
        out[name] = m
    return out


def paired_comparisons(ep_list: List[Dict]) -> Dict:
    pairs = [
        ("static_blend", "fisher896_tr_b100"),
        ("static_blend", "split_fisher_tr_b100"),
        ("static_blend", "split_fisher_tr_b070"),
        ("fisher896_tr_b100", "split_fisher_tr_b100"),
        ("static_blend", "casc_cos_to_896"),
        ("static_blend", "casc_mahal_cal_to_896_t085"),
        ("static_blend", "casc_mahal_cal_to_split_t085"),
        ("casc_cos_to_896", "casc_mahal_cal_to_896_t085"),
        ("casc_cos_to_896", "casc_mahal_cal_to_split_t085"),
        ("tier1_cosine", "tier1_mahal_cal"),
    ]
    res = {}
    for a, b in pairs:
        res[f"{b}_vs_{a}"] = {
            met: paired_stats(
                np.array([e[a][met] for e in ep_list], dtype=np.float64),
                np.array([e[b][met] for e in ep_list], dtype=np.float64),
                f"{b} minus {a} ({met})",
            )
            for met in ("acc", "f1", "fnr", "aurc_shannon")
        }
    return res


def run_pd_protocols() -> Dict:
    pd_cache = torch.load(PD_CACHE, map_location="cpu", weights_only=False)
    classes = pd_cache["classes"]; C = len(classes)
    tr_y = pd_cache["train_labels"].numpy()
    tr_bio8, tr_dino8 = pd_cache["train_bio_8view"], pd_cache["train_dino_8view"]
    te_y = pd_cache["test_labels"].numpy()
    te_bio, te_dino, tp = pd_cache["test_bio"], pd_cache["test_dino"], pd_cache["text_protos"]
    tr_idx_c = [np.where(tr_y == c)[0].tolist() for c in range(C)]
    te_idx_c = [np.where(te_y == c)[0].tolist() for c in range(C)]

    # P1: 5-way 5-shot (Fixed & Fresh, w_sup=1)
    rng_pool = random.Random(SEED)
    si_fixed = []
    for c in range(C):
        sh = tr_idx_c[c].copy(); rng_pool.shuffle(sh); si_fixed.extend(sh[:K_SHOT])
    si_fixed_np = np.array(si_fixed)
    rng_fix = random.Random(SEED); rng_fr = random.Random(SEED)
    rec_fix, rec_fr = [], []
    for _ in range(50):
        samp = rng_fix.sample(range(C), 5); cmap = {o: l for l, o in enumerate(samp)}
        sub_c = [classes[o] for o in samp]
        sub_h = [i for i, c in enumerate(sub_c) if c in PD_HEALTHY_NAMES]
        sub_sp = np.array([species_of(c) for c in sub_c])
        qi = np.concatenate([te_idx_c[o] for o in samp])
        qy = np.array([cmap[v] for v in te_y[qi]], dtype=np.int64)

        idx_f = si_fixed_np[np.isin(tr_y[si_fixed_np], samp)]
        sy_f = torch.repeat_interleave(torch.tensor([cmap[int(v)] for v in tr_y[idx_f]], dtype=torch.long), N_VIEWS)
        rec_fix.append(eval_all_on_episode(
            tr_bio8[idx_f].reshape(-1, 512), tr_dino8[idx_f].reshape(-1, 384), sy_f,
            te_bio[qi], te_dino[qi], qy, tp[samp], 5, sub_h, sub_sp, 1, 2, None, s_split=0.02,
        ))

        si_e, sy_e = [], []
        for o in samp:
            sh = tr_idx_c[o].copy(); rng_fr.shuffle(sh); si_e.extend(sh[:K_SHOT]); sy_e.extend([cmap[o]] * K_SHOT)
        idx_r = np.array(si_e)
        sy_r = torch.repeat_interleave(torch.tensor(sy_e, dtype=torch.long), N_VIEWS)
        rec_fr.append(eval_all_on_episode(
            tr_bio8[idx_r].reshape(-1, 512), tr_dino8[idx_r].reshape(-1, 384), sy_r,
            te_bio[qi], te_dino[qi], qy, tp[samp], 5, sub_h, sub_sp, 1, 2, None, s_split=0.02,
        ))

    # P2: 27-way 30-seed (252 & 246)
    rows = list(csv.DictReader(open(MANIFEST_CSV, encoding="utf-8")))
    tr_md5s = {r["md5"] for r in rows if r["split"] == "train"}
    dup_rels = {r["relative_path"] for r in rows if r["split"] == "test" and r["md5"] in tr_md5s}
    te_rels = [str(Path(p).relative_to(ROOT / "plantdoc")) for p in pd_cache["test_paths"]]
    clean_mask = np.array([r not in dup_rels for r in te_rels], dtype=bool)
    h_27 = [i for i, c in enumerate(classes) if c in PD_HEALTHY_NAMES]
    sp_27 = np.array([species_of(c) for c in classes])

    rec_252, rec_246 = [], []
    for ep in range(N_SEEDS):
        rng = random.Random(SEED + ep * 17)
        si = []
        for c in range(C):
            sh = tr_idx_c[c].copy(); rng.shuffle(sh); si.extend(sh[:K_SHOT])
        si_np = np.array(si)
        sb, sd = tr_bio8[si_np].reshape(-1, 512), tr_dino8[si_np].reshape(-1, 384)
        sy = torch.repeat_interleave(torch.tensor(tr_y[si_np], dtype=torch.long), N_VIEWS)
        rec_252.append(eval_all_on_episode(
            sb, sd, sy, te_bio, te_dino, te_y, tp, C, h_27, sp_27, 1, 2, None, s_split=0.02,
        ))
        rec_246.append(eval_all_on_episode(
            sb, sd, sy, te_bio[clean_mask], te_dino[clean_mask], te_y[clean_mask],
            tp, C, h_27, sp_27, 1, 2, None, s_split=0.02,
        ))

    return {
        "pd_5way_fixed_w1": {**summarize_episodes(rec_fix), "paired": paired_comparisons(rec_fix)},
        "pd_5way_fresh_w1": {**summarize_episodes(rec_fr), "paired": paired_comparisons(rec_fr)},
        "pd_27way_30seed_252": {**summarize_episodes(rec_252), "paired": paired_comparisons(rec_252)},
        "pd_27way_30seed_246": {**summarize_episodes(rec_246), "paired": paired_comparisons(rec_246)},
    }


def run_pv_8view_protocol() -> Dict:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = load_backbones(device)
    aug_bio = build_augmentation_pipeline(*extract_norm_stats(models.bioclip_transforms))
    aug_dino = build_augmentation_pipeline(models.dino_config["mean"], models.dino_config["std"])

    pv = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    classes = pv["novel_classes"]; C = len(classes)
    tp = pv["bio_text_protos"]
    all_bio, all_dino, all_y, paths = pv["bio_feats"], pv["dino_feats"], pv["labels"].numpy(), pv["paths"]
    h_idx = [i for i, c in enumerate(classes) if "healthy" in c.lower()]
    sp_arr = np.array([c.split("___")[0].lower() for c in classes])

    def extract_8v(sup_paths: List[str]) -> Tuple[torch.Tensor, torch.Tensor]:
        b_all, d_all = [], []
        for i, p in enumerate(sup_paths):
            torch.manual_seed(SEED + 10_000 + i)
            img = Image.open(p).convert("RGB")
            b_all.extend([models.bioclip_transforms(img)] + [aug_bio(img) for _ in range(N_VIEWS - 1)])
            d_all.extend([models.dino_transforms(img)] + [aug_dino(img) for _ in range(N_VIEWS - 1)])
        bo, do = [], []
        with torch.no_grad():
            for i in range(0, len(b_all), 64):
                bt = torch.stack(b_all[i:i + 64]).to(device)
                dt = torch.stack(d_all[i:i + 64]).to(device)
                bo.append(F.normalize(models.bioclip_model.encode_image(bt), dim=-1).cpu())
                do.append(F.normalize(models.dino_model(dt), dim=-1).cpu())
        return torch.cat(bo), torch.cat(do)

    rec_pv = []
    for ep in range(30):
        rng = random.Random(SEED + ep * 17)
        sup_idx, qry_idx = [], []
        for c in range(C):
            ci = np.where(all_y == c)[0].tolist(); rng.shuffle(ci)
            sup_idx.extend(ci[:5]); qry_idx.extend(ci[5:])
        sb, sd = extract_8v([paths[i] for i in sup_idx])
        sy = torch.tensor(np.repeat(all_y[sup_idx], N_VIEWS), dtype=torch.long)
        res = eval_all_on_episode(
            sb, sd, sy, all_bio[qry_idx], all_dino[qry_idx], all_y[qry_idx],
            tp, C, h_idx, sp_arr, 3, 20, 0.70, s_split=0.02,
        )
        rec_pv.append(res)
        if (ep + 1) % 10 == 0 or ep == 0:
            print(
                f"  [PV 8-view ep {ep+1:02d}/30] 896_tr={res['fisher896_tr_b100']['acc']:.2f}% (FNR {res['fisher896_tr_b100']['fnr']:.2f}%) | "
                f"Split_tr={res['split_fisher_tr_b100']['acc']:.2f}% (FNR {res['split_fisher_tr_b100']['fnr']:.2f}%) | "
                f"Casc_Mahal_t085={res['casc_mahal_cal_to_896_t085']['acc']:.2f}% (exit {res['casc_mahal_cal_to_896_t085']['fast_exit_pct']:.1f}%)",
                flush=True,
            )

    return {**summarize_episodes(rec_pv), "paired": paired_comparisons(rec_pv)}


def main():
    t0 = time.time()
    print("[1/2] Running PlantDoc matched protocols (5-way Fixed/Fresh + 27-way 30-seed)...", flush=True)
    pd_res = run_pd_protocols()
    print(f"  [PlantDoc done in {time.time() - t0:.1f}s]", flush=True)

    print("[2/2] Running PlantVillage 8-view matched protocol (30 episodes GPU)...", flush=True)
    t_pv = time.time()
    pv_res = run_pv_8view_protocol()
    print(f"  [PlantVillage 8-view done in {time.time() - t_pv:.1f}s]", flush=True)

    payload = {
        "date": "2026-12-05",
        "s_cal_pv_nll": S_CAL,
        "plantdoc": pd_res,
        "plantvillage_8view": pv_res,
        "total_runtime_seconds": round(time.time() - t0, 1),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[OK] Saved {OUT_PATH} (total {time.time() - t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
