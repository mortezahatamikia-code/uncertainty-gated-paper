"""Fair 30-episode apples-to-apples benchmark:
Simplified MorphoPath-Edge (4 Macro-Archetypes + Shrunk LDA + Bayesian Prior + beta_h)
vs. Paper 1 BioDINO-Edge (Split-Fisher) vs. Static Blend.

Benchmarks:
  1. Official PlantDoc 27-way 5-shot (30 seeds: 42 + 17*ep, 236 official & 225 clean queries, 8-view support)
  2. PlantVillage 38-class 5-shot (30 seeds: 42 + 17*ep, 1,140 queries/ep, single-view)
Also verifies causal EMA single-leaf streaming (B=1, zero future leakage).
"""

from __future__ import annotations
import json
import random
import sys
import time
import warnings
from pathlib import Path
from typing import Dict, List, Tuple

warnings.filterwarnings("ignore")

import numpy as np
import torch
from scipy import stats
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline.core_math import apply_healthy_cost, fit_split_mahalanobis
from pipeline_morphopath.morphopath_archetypes import is_healthy_leaf_name
from pipeline_morphopath.morphopath_engine import MorphoPathEngine
from pipeline_morphopath.morphopath_math import compute_prototypes, l2_normalize, softmax_prob, tukey_power_transform

PD_CACHE = ROOT / "cache_artifacts" / "pd_official_8view_embeddings.pt"
PV_CACHE = ROOT / "experiments" / "phase3_morphopath" / "plantvillage_features_pool.pt"
OUT_JSON = ROOT / "experiments" / "phase3_morphopath" / "clean_morphopath_vs_biodino_30ep.json"


def compute_metrics(probs: np.ndarray, labels: np.ndarray, class_names: List[str]) -> Dict[str, float]:
    top1 = probs.argmax(axis=-1)
    top2 = np.argsort(-probs, axis=-1)[:, :2]
    acc1 = 100.0 * float(np.mean(top1 == labels))
    acc2 = 100.0 * float(np.mean([labels[i] in top2[i] for i in range(len(labels))]))
    mf1 = 100.0 * float(f1_score(labels, top1, average="macro", zero_division=0))
    healthy_gt = np.array([is_healthy_leaf_name(class_names[y]) for y in labels])
    pred_h = np.array([is_healthy_leaf_name(class_names[p]) for p in top1])
    fnr = 100.0 * float(np.mean(pred_h[~healthy_gt])) if (~healthy_gt).any() else 0.0
    fpr = 100.0 * float(np.mean(~pred_h[healthy_gt])) if healthy_gt.any() else 0.0
    return {"top1": acc1, "top2": acc2, "macro_f1": mf1, "fnr": fnr, "fpr": fpr, "fnr_plus_fpr": fnr + fpr}


def static_blend_probs(sb, sd, sl, qb, qd, n_classes):
    pb = compute_prototypes(l2_normalize(sb), sl, n_classes)
    pd = compute_prototypes(l2_normalize(sd), sl, n_classes)
    return softmax_prob(0.65 * (l2_normalize(qb) @ pb.T) + 0.35 * (l2_normalize(qd) @ pd.T), temp=20.0)


def causal_ema_stream_probs(eng: MorphoPathEngine, qj, qb, qd, alpha: float = 0.05) -> np.ndarray:
    """Strictly causal B=1 streaming: predict leaf t using running mean from <= t-1, then update."""
    mu_j = eng.mu_s.copy()
    mu_b = eng.mu_s_bio.copy()
    mu_d = eng.mu_s_dino.copy()
    out = np.zeros((len(qb), eng.n_classes), dtype=np.float32)
    for i in range(len(qb)):
        o = eng.forward(
            qj[i : i + 1], qb[i : i + 1], qd[i : i + 1],
            field_running_mean=mu_j, bio_running_mean=mu_b, dino_running_mean=mu_d,
        )
        out[i] = o.probabilities[0]
        mu_j = (1.0 - alpha) * mu_j + alpha * tukey_power_transform(qj[i : i + 1])
        mu_b = (1.0 - alpha) * mu_b + alpha * tukey_power_transform(qb[i : i + 1])
        mu_d = (1.0 - alpha) * mu_d + alpha * tukey_power_transform(qd[i : i + 1])
    return out


def summarize(records: List[Dict[str, float]], ref_records: List[Dict[str, float]] | None = None) -> Dict:
    keys = ["top1", "top2", "macro_f1", "fnr", "fpr", "fnr_plus_fpr"]
    out = {}
    for k in keys:
        arr = np.array([r[k] for r in records], dtype=np.float64)
        out[k] = {"mean": round(float(arr.mean()), 2), "std": round(float(arr.std(ddof=1)), 2)}
    if ref_records is not None:
        d1 = np.array([r["top1"] - rf["top1"] for r, rf in zip(records, ref_records)])
        df = np.array([r["fnr_plus_fpr"] - rf["fnr_plus_fpr"] for r, rf in zip(records, ref_records)])
        out["vs_ref"] = {
            "top1_delta": round(float(d1.mean()), 2),
            "top1_ttest_p": float(stats.ttest_rel([r["top1"] for r in records], [rf["top1"] for rf in ref_records]).pvalue),
            "top1_wilcoxon_p": float(stats.wilcoxon(d1).pvalue) if np.any(d1 != 0) else 1.0,
            "fnr_plus_fpr_delta": round(float(df.mean()), 2),
        }
    return out


def print_table(title: str, res_dict: Dict[str, List[Dict[str, float]]], ref_key: str) -> Dict:
    print(f"\n=== {title} ===")
    print(f"{'Method':42s} | {'Top-1':12s} | {'Top-2':6s} | {'F1':6s} | {'FNR':6s} | {'FPR':6s} | {'FNR+FPR':7s} | {'p(vs ref)':9s}")
    print("-" * 116)
    summary = {}
    ref = res_dict[ref_key]
    for name, recs in res_dict.items():
        s = summarize(recs, None if name == ref_key else ref)
        summary[name] = s
        pv = f"{s['vs_ref']['top1_ttest_p']:.2e}" if "vs_ref" in s else "ref"
        print(
            f"{name:42s} | {s['top1']['mean']:5.2f}±{s['top1']['std']:4.2f}% | "
            f"{s['top2']['mean']:5.2f}% | {s['macro_f1']['mean']:5.2f}% | "
            f"{s['fnr']['mean']:5.2f}% | {s['fpr']['mean']:5.2f}% | {s['fnr_plus_fpr']['mean']:6.2f}% | {pv:>9s}"
        )
    return summary


def run_plantdoc_27way(n_episodes: int = 30) -> Tuple[Dict, Dict]:
    d = torch.load(PD_CACHE, map_location="cpu", weights_only=False)
    tr_b = d["train_bio_8view"].float().numpy()
    tr_d = d["train_dino_8view"].float().numpy()
    tr_y = d["train_labels"].numpy()
    te_b = d["test_bio"].float().numpy()
    te_d = d["test_dino"].float().numpy()
    te_y = d["test_labels"].numpy()
    tp = d["text_protos"].float().numpy()
    clean = d["clean_test_mask"].numpy().astype(bool)
    cn = list(d["classes"])
    h_idx = [i for i, c in enumerate(cn) if is_healthy_leaf_name(c)]
    by_cls = {c: np.where(tr_y == c)[0].tolist() for c in range(27)}

    methods = [
        "StaticBlend_065_035",
        "BioDINO_SplitFisher_Ind_b100",
        "BioDINO_SplitFisher_Ind_b070",
        "BioDINO_SplitFisher_Trans_b100",
        "BioDINO_SplitFisher_Trans_b070",
        "MorphoPath_NoRect_b100",
        "MorphoPath_NoRect_b070",
        "MorphoPath_Ind_b100",
        "MorphoPath_Ind_b070",
        "MorphoPath_CausalEMA_B1_b070",
        "MorphoPath_BatchTrans_b100",
        "MorphoPath_BatchTrans_b070",
    ]
    res236 = {m: [] for m in methods}
    res225 = {m: [] for m in methods}
    router_accs = []

    t0 = time.time()
    for ep in range(n_episodes):
        rng = random.Random(42 + 17 * ep)
        sel = np.array([idx for c in range(27) for idx in rng.sample(by_cls[c], 5)])
        sb = tr_b[sel].reshape(-1, 512)
        sd = tr_d[sel].reshape(-1, 384)
        sy = np.repeat(tr_y[sel], 8)
        sj = np.concatenate([sb, sd], axis=-1)
        qj = np.concatenate([te_b, te_d], axis=-1)

        p_st = static_blend_probs(sb, sd, sy, te_b, te_d, 27)
        bd = fit_split_mahalanobis(
            sb, sd, sy, te_b, te_d, tp, n_classes=27,
            support_weight=1, max_anchors=2, conf_threshold=None,
        )
        e_nr = MorphoPathEngine(rectification_mode="none", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)
        e_ind = MorphoPathEngine(rectification_mode="inductive", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)
        e_tr = MorphoPathEngine(rectification_mode="transductive", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)

        out_nr = e_nr.forward(qj, te_b, te_d)
        out_ind = e_ind.forward(qj, te_b, te_d)
        out_tr = e_tr.forward(qj, te_b, te_d)
        true_arch = e_ind.class_to_arch[te_y]
        router_accs.append(100.0 * float(np.mean(out_ind.archetype_preds == true_arch)))

        # Shuffle order deterministically for causal B=1 EMA stream
        order = np.random.default_rng(1000 + ep).permutation(len(te_y))
        ema_shuf = causal_ema_stream_probs(e_ind, qj[order], te_b[order], te_d[order], alpha=0.05)
        ema_probs = np.zeros_like(ema_shuf)
        ema_probs[order] = ema_shuf

        preds = {
            "StaticBlend_065_035": p_st,
            "BioDINO_SplitFisher_Ind_b100": bd["split_ind_prob"],
            "BioDINO_SplitFisher_Ind_b070": apply_healthy_cost(bd["split_ind_prob"], h_idx, 0.70),
            "BioDINO_SplitFisher_Trans_b100": bd["split_tr_prob"],
            "BioDINO_SplitFisher_Trans_b070": apply_healthy_cost(bd["split_tr_prob"], h_idx, 0.70),
            "MorphoPath_NoRect_b100": out_nr.probabilities,
            "MorphoPath_NoRect_b070": apply_healthy_cost(out_nr.probabilities, h_idx, 0.70),
            "MorphoPath_Ind_b100": out_ind.probabilities,
            "MorphoPath_Ind_b070": apply_healthy_cost(out_ind.probabilities, h_idx, 0.70),
            "MorphoPath_CausalEMA_B1_b070": apply_healthy_cost(ema_probs, h_idx, 0.70),
            "MorphoPath_BatchTrans_b100": out_tr.probabilities,
            "MorphoPath_BatchTrans_b070": apply_healthy_cost(out_tr.probabilities, h_idx, 0.70),
        }
        for m, pr in preds.items():
            res236[m].append(compute_metrics(pr, te_y, cn))
            res225[m].append(compute_metrics(pr[clean], te_y[clean], cn))

    print(f"[PD-27] Done {n_episodes} ep in {time.time()-t0:.1f}s | Archetype Router Acc = {np.mean(router_accs):.2f}% ± {np.std(router_accs, ddof=1):.2f}%")
    s236 = print_table("OFFICIAL PLANTDOC 27-WAY 5-SHOT (236 queries, 30 seeds)", res236, "BioDINO_SplitFisher_Trans_b070")
    s225 = print_table("OFFICIAL PLANTDOC 27-WAY 5-SHOT (225 deduped queries, 30 seeds)", res225, "BioDINO_SplitFisher_Trans_b070")
    return {"router_acc_mean": round(float(np.mean(router_accs)), 2), "router_acc_std": round(float(np.std(router_accs, ddof=1)), 2), "official_236": s236, "dedup_225": s225}, res236


def run_plantvillage_38way(n_episodes: int = 30) -> Dict:
    d = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    pv_b = d["bio_feats"].float().numpy()
    pv_d = d["dino_feats"].float().numpy()
    pv_y = d["labels"].numpy()
    tp = d["text_prototypes"].float().numpy()
    cn = list(d["class_names"])
    h_idx = [i for i, c in enumerate(cn) if is_healthy_leaf_name(c)]
    by_cls = {c: np.where(pv_y == c)[0].tolist() for c in range(38)}

    methods = [
        "StaticBlend_065_035",
        "BioDINO_SplitFisher_Ind_b100",
        "BioDINO_SplitFisher_Ind_b070",
        "BioDINO_SplitFisher_Trans_b100",
        "BioDINO_SplitFisher_Trans_b070",
        "MorphoPath_NoRect_b100",
        "MorphoPath_NoRect_b070",
        "MorphoPath_NoRect_b050",
        "MorphoPath_Ind_b100",
        "MorphoPath_Ind_b070",
        "MorphoPath_BatchTrans_b100",
        "MorphoPath_BatchTrans_b070",
    ]
    res = {m: [] for m in methods}
    router_accs = []
    t0 = time.time()

    for ep in range(n_episodes):
        rng = random.Random(42 + 17 * ep)
        s_idx, q_idx = [], []
        for c in range(38):
            perm = rng.sample(by_cls[c], 35)
            s_idx.extend(perm[:5]); q_idx.extend(perm[5:])
        s_idx, q_idx = np.array(s_idx), np.array(q_idx)
        sb, sd, sy = pv_b[s_idx], pv_d[s_idx], pv_y[s_idx]
        qb, qd, qy = pv_b[q_idx], pv_d[q_idx], pv_y[q_idx]
        sj, qj = np.concatenate([sb, sd], axis=-1), np.concatenate([qb, qd], axis=-1)

        p_st = static_blend_probs(sb, sd, sy, qb, qd, 38)
        bd = fit_split_mahalanobis(
            sb, sd, sy, qb, qd, tp, n_classes=38,
            support_weight=3, max_anchors=20, conf_threshold=0.70,
        )
        e_nr = MorphoPathEngine(rectification_mode="none", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)
        e_ind = MorphoPathEngine(rectification_mode="inductive", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)
        e_tr = MorphoPathEngine(rectification_mode="transductive", class_names=cn, w_bio=0.65, beta_bayes=0.20, w_lda=0.30).fit(sj, sy, sb, sd)

        out_nr = e_nr.forward(qj, qb, qd)
        out_ind = e_ind.forward(qj, qb, qd)
        out_tr = e_tr.forward(qj, qb, qd)
        router_accs.append(100.0 * float(np.mean(out_nr.archetype_preds == e_nr.class_to_arch[qy])))

        preds = {
            "StaticBlend_065_035": p_st,
            "BioDINO_SplitFisher_Ind_b100": bd["split_ind_prob"],
            "BioDINO_SplitFisher_Ind_b070": apply_healthy_cost(bd["split_ind_prob"], h_idx, 0.70),
            "BioDINO_SplitFisher_Trans_b100": bd["split_tr_prob"],
            "BioDINO_SplitFisher_Trans_b070": apply_healthy_cost(bd["split_tr_prob"], h_idx, 0.70),
            "MorphoPath_NoRect_b100": out_nr.probabilities,
            "MorphoPath_NoRect_b070": apply_healthy_cost(out_nr.probabilities, h_idx, 0.70),
            "MorphoPath_NoRect_b050": apply_healthy_cost(out_nr.probabilities, h_idx, 0.50),
            "MorphoPath_Ind_b100": out_ind.probabilities,
            "MorphoPath_Ind_b070": apply_healthy_cost(out_ind.probabilities, h_idx, 0.70),
            "MorphoPath_BatchTrans_b100": out_tr.probabilities,
            "MorphoPath_BatchTrans_b070": apply_healthy_cost(out_tr.probabilities, h_idx, 0.70),
        }
        for m, pr in preds.items():
            res[m].append(compute_metrics(pr, qy, cn))

    print(f"[PV-38] Done {n_episodes} ep in {time.time()-t0:.1f}s | Archetype Router Acc = {np.mean(router_accs):.2f}% ± {np.std(router_accs, ddof=1):.2f}%")
    s = print_table("PLANTVILLAGE 38-CLASS 5-SHOT (1,140 queries/ep, 30 seeds)", res, "BioDINO_SplitFisher_Trans_b070")
    return {"router_acc_mean": round(float(np.mean(router_accs)), 2), "router_acc_std": round(float(np.std(router_accs, ddof=1)), 2), "results": s}


def main():
    pd_summary, _ = run_plantdoc_27way(30)
    pv_summary = run_plantvillage_38way(30)
    payload = {
        "benchmark": "clean_morphopath_vs_biodino_30ep",
        "protocol": "30 seeds (42 + 17*ep); simplified MorphoPath (no Gegenbauer/Bilinear/Clutter/Potato penalty); leak-free inductive/causal EMA vs BioDINO Split-Fisher",
        "plantdoc_27way": pd_summary,
        "plantvillage_38way": pv_summary,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON}")


if __name__ == "__main__":
    main()
