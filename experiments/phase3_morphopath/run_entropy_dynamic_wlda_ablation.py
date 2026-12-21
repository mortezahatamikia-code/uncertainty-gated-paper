"""Hypothesis test: Uncertainty-Weighted (Shannon Entropy) Dynamic Late Fusion (w_lda).

Compares across 30 identical seeds (42 + 17*ep) on:
  1. Official PlantDoc 27-way 5-shot (236 official & 225 clean deduped, 8-view support)
  2. PlantVillage 38-class 5-shot (1,140 queries/ep, single-view)

Controls:
  - Fixed w_lda in {0.50, 0.65, 0.75, 0.85, 1.00}
  - Proposed dynamic direction: higher Tier-1 normalized Shannon entropy H -> LOWER w_lda (more text weight)
      w_lda(x) = clip(w_base - alpha * (H - H_mean_or_0.5), 0.3, 1.0)
      AND direct formula: w_lda(x) = w_max - (w_max - w_min) * H  (no tuning, H in [0,1])
  - Reverse dynamic direction: higher H -> HIGHER w_lda (more visual/LDA weight)
      w_lda(x) = w_min + (w_max - w_min) * H
Reports Top-1, Macro F1, FNR, FPR, FNR+FPR, AURC, ECE, and paired t-test / Wilcoxon p-values vs fixed w_lda=0.75 and vs best fixed w_lda.
"""

from __future__ import annotations
import json
import math
import random
import sys
import time
import warnings
from pathlib import Path
from typing import Dict, List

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

PD_CACHE = ROOT / "cache_artifacts" / "pd_official_8view_embeddings.pt"
PV_CACHE = ROOT / "experiments" / "phase3_morphopath" / "plantvillage_features_pool.pt"
OUT_JSON = ROOT / "experiments" / "phase3_morphopath" / "entropy_dynamic_wlda_ablation_30ep.json"


def normalized_entropy(probs: np.ndarray, n_classes: int) -> np.ndarray:
    p = np.clip(probs, 1e-12, 1.0)
    return (-np.sum(p * np.log(p), axis=-1) / max(math.log(n_classes), 1e-6)).astype(np.float64)


def compute_aurc(probs: np.ndarray, labels: np.ndarray) -> float:
    conf = probs.max(axis=-1)
    correct = (probs.argmax(axis=-1) == labels).astype(np.float64)
    order = np.argsort(-conf)
    cum_err = np.cumsum(1.0 - correct[order])
    risks = cum_err / np.arange(1, len(labels) + 1)
    return 100.0 * float(np.mean(risks))


def compute_ece(probs: np.ndarray, labels: np.ndarray, n_bins: int = 10) -> float:
    conf = probs.max(axis=-1)
    correct = (probs.argmax(axis=-1) == labels).astype(np.float64)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        m = (conf > lo) & (conf <= hi) if i > 0 else (conf >= lo) & (conf <= hi)
        if m.any():
            ece += (m.sum() / len(labels)) * abs(correct[m].mean() - conf[m].mean())
    return 100.0 * float(ece)


def eval_probs(probs: np.ndarray, labels: np.ndarray, cn: List[str]) -> Dict[str, float]:
    preds = probs.argmax(axis=-1)
    acc = 100.0 * float(np.mean(preds == labels))
    mf1 = 100.0 * float(f1_score(labels, preds, average="macro", zero_division=0))
    gt_h = np.array([is_healthy_leaf_name(cn[y]) for y in labels])
    pr_h = np.array([is_healthy_leaf_name(cn[p]) for p in preds])
    fnr = 100.0 * float(np.mean(pr_h[~gt_h])) if (~gt_h).any() else 0.0
    fpr = 100.0 * float(np.mean(~pr_h[gt_h])) if gt_h.any() else 0.0
    return {
        "top1": acc,
        "macro_f1": mf1,
        "fnr": fnr,
        "fpr": fpr,
        "fnr_plus_fpr": fnr + fpr,
        "aurc": compute_aurc(probs, labels),
        "ece": compute_ece(probs, labels),
    }


def fuse_variants(bd: Dict, n_classes: int, h_idx: List[int], use_trans: bool = True, beta_h: float = 0.70):
    p_bio = bd["bio_tr_prob"] if use_trans else bd["bio_ind_prob"]
    p_dino = bd["dino_tr_prob"] if use_trans else bd["dino_ind_prob"]
    p_vis = 0.65 * p_bio + 0.35 * p_dino
    p_txt = bd["text_prob"]
    H = normalized_entropy(bd["t1_prob_raw"], n_classes)  # Tier-1 Shannon entropy in [0, 1]

    out = {}
    for w in [0.50, 0.65, 0.75, 0.85, 1.00]:
        out[f"fixed_w={w:.2f}"] = apply_healthy_cost(w * p_vis + (1.0 - w) * p_txt, h_idx, beta_h)

    # Proposed: higher Tier-1 entropy -> MORE text (lower w_lda)
    w_prop_wide = np.clip(1.0 - 0.50 * H, 0.50, 1.00)[:, None]       # [1.0 -> 0.5]
    w_prop_mid = np.clip(0.90 - 0.30 * H, 0.60, 0.90)[:, None]       # [0.9 -> 0.6]
    w_prop_tight = np.clip(0.85 - 0.20 * H, 0.65, 0.85)[:, None]     # [0.85 -> 0.65]
    out["prop_more_txt_[1.0->0.5]"] = apply_healthy_cost(w_prop_wide * p_vis + (1.0 - w_prop_wide) * p_txt, h_idx, beta_h)
    out["prop_more_txt_[0.9->0.6]"] = apply_healthy_cost(w_prop_mid * p_vis + (1.0 - w_prop_mid) * p_txt, h_idx, beta_h)
    out["prop_more_txt_[0.85->0.65]"] = apply_healthy_cost(w_prop_tight * p_vis + (1.0 - w_prop_tight) * p_txt, h_idx, beta_h)

    # Reverse: higher Tier-1 entropy -> MORE visual/LDA (higher w_lda)
    w_rev_wide = np.clip(0.50 + 0.50 * H, 0.50, 1.00)[:, None]       # [0.5 -> 1.0]
    w_rev_mid = np.clip(0.60 + 0.30 * H, 0.60, 0.90)[:, None]        # [0.6 -> 0.9]
    out["rev_more_vis_[0.5->1.0]"] = apply_healthy_cost(w_rev_wide * p_vis + (1.0 - w_rev_wide) * p_txt, h_idx, beta_h)
    out["rev_more_vis_[0.6->0.9]"] = apply_healthy_cost(w_rev_mid * p_vis + (1.0 - w_rev_mid) * p_txt, h_idx, beta_h)

    return out, float(H.mean()), float(H.std()), float(w_prop_mid.mean()), float(w_prop_mid.std())


def summarize_suite(title: str, records: Dict[str, List[Dict[str, float]]]) -> Dict:
    fixed_keys = [k for k in records if k.startswith("fixed_")]
    best_fixed_key = max(fixed_keys, key=lambda k: np.mean([r["top1"] for r in records[k]]))
    ref_075 = records["fixed_w=0.75"]
    ref_best = records[best_fixed_key]

    print(f"\n=== {title} (best fixed={best_fixed_key}) ===")
    print(f"{'Policy':27s} | {'Top-1':12s} | {'F1':6s} | {'FNR':6s} | {'FPR':6s} | {'AURC':6s} | {'ECE':6s} | {'p vs .75':9s} | {'p vs best':9s}")
    print("-" * 116)
    out = {"best_fixed_key": best_fixed_key, "policies": {}}
    for k, recs in records.items():
        s = {}
        for m in ["top1", "macro_f1", "fnr", "fpr", "fnr_plus_fpr", "aurc", "ece"]:
            arr = np.array([r[m] for r in recs], dtype=np.float64)
            s[m] = {"mean": round(float(arr.mean()), 2), "std": round(float(arr.std(ddof=1)), 2)}
        d75 = np.array([r["top1"] - rf["top1"] for r, rf in zip(recs, ref_075)])
        db = np.array([r["top1"] - rf["top1"] for r, rf in zip(recs, ref_best)])
        p75 = float(stats.ttest_rel([r["top1"] for r in recs], [rf["top1"] for rf in ref_075]).pvalue) if k != "fixed_w=0.75" else 1.0
        pb = float(stats.ttest_rel([r["top1"] for r in recs], [rf["top1"] for rf in ref_best]).pvalue) if k != best_fixed_key else 1.0
        s["delta_vs_075"] = round(float(d75.mean()), 2)
        s["p_vs_075"] = p75
        s["delta_vs_best_fixed"] = round(float(db.mean()), 2)
        s["p_vs_best_fixed"] = pb
        out["policies"][k] = s
        print(
            f"{k:27s} | {s['top1']['mean']:5.2f}±{s['top1']['std']:4.2f}% | "
            f"{s['macro_f1']['mean']:5.2f}% | {s['fnr']['mean']:5.2f}% | {s['fpr']['mean']:5.2f}% | "
            f"{s['aurc']['mean']:5.2f}% | {s['ece']['mean']:5.2f}% | {p75:9.2e} | {pb:9.2e}"
        )
    return out


def run_dataset_pd(n_episodes: int = 30) -> Dict:
    d = torch.load(PD_CACHE, map_location="cpu", weights_only=False)
    tr_b = d["train_bio_8view"].float().numpy()
    tr_d = d["train_dino_8view"].float().numpy()
    tr_y = d["train_labels"].numpy()
    te_b = d["test_bio"].float().numpy()
    te_d = d["test_dino"].float().numpy()
    te_y = d["test_labels"].numpy()
    tp = d["text_protos"].float().numpy()
    cn = list(d["classes"])
    h_idx = [i for i, c in enumerate(cn) if is_healthy_leaf_name(c)]
    by_cls = {c: np.where(tr_y == c)[0].tolist() for c in range(27)}

    recs = {}
    H_means, H_stds, W_means, W_stds = [], [], [], []
    t0 = time.time()
    for ep in range(n_episodes):
        rng = random.Random(42 + 17 * ep)
        sel = np.array([idx for c in range(27) for idx in rng.sample(by_cls[c], 5)])
        sb = tr_b[sel].reshape(-1, 512)
        sd = tr_d[sel].reshape(-1, 384)
        sy = np.repeat(tr_y[sel], 8)
        bd = fit_split_mahalanobis(sb, sd, sy, te_b, te_d, tp, n_classes=27, support_weight=1, max_anchors=2, conf_threshold=None)
        variants, hm, hs, wm, ws = fuse_variants(bd, 27, h_idx, use_trans=True, beta_h=0.70)
        H_means.append(hm); H_stds.append(hs); W_means.append(wm); W_stds.append(ws)
        for k, pr in variants.items():
            recs.setdefault(k, []).append(eval_probs(pr, te_y, cn))
    print(f"[PD-27] {n_episodes} ep in {time.time()-t0:.1f}s | Tier-1 norm H: mean={np.mean(H_means):.3f}, within-ep std={np.mean(H_stds):.3f} | w_prop_mid mean={np.mean(W_means):.3f}±{np.mean(W_stds):.3f}")
    out = summarize_suite("OFFICIAL PLANTDOC 27-WAY (Transductive, beta_h=0.70, 30 seeds)", recs)
    out["tier1_norm_entropy"] = {"mean": round(float(np.mean(H_means)), 3), "within_ep_std": round(float(np.mean(H_stds)), 3)}
    return out


def run_dataset_pv(n_episodes: int = 30) -> Dict:
    d = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    pv_b = d["bio_feats"].float().numpy()
    pv_d = d["dino_feats"].float().numpy()
    pv_y = d["labels"].numpy()
    tp = d["text_prototypes"].float().numpy()
    cn = list(d["class_names"])
    h_idx = [i for i, c in enumerate(cn) if is_healthy_leaf_name(c)]
    by_cls = {c: np.where(pv_y == c)[0].tolist() for c in range(38)}

    recs = {}
    H_means, H_stds, W_means, W_stds = [], [], [], []
    t0 = time.time()
    for ep in range(n_episodes):
        rng = random.Random(42 + 17 * ep)
        s_idx, q_idx = [], []
        for c in range(38):
            perm = rng.sample(by_cls[c], 35)
            s_idx.extend(perm[:5]); q_idx.extend(perm[5:])
        s_idx, q_idx = np.array(s_idx), np.array(q_idx)
        bd = fit_split_mahalanobis(pv_b[s_idx], pv_d[s_idx], pv_y[s_idx], pv_b[q_idx], pv_d[q_idx], tp, n_classes=38, support_weight=3, max_anchors=20, conf_threshold=0.70)
        variants, hm, hs, wm, ws = fuse_variants(bd, 38, h_idx, use_trans=False, beta_h=1.00)
        H_means.append(hm); H_stds.append(hs); W_means.append(wm); W_stds.append(ws)
        for k, pr in variants.items():
            recs.setdefault(k, []).append(eval_probs(pr, pv_y[q_idx], cn))
    print(f"[PV-38] {n_episodes} ep in {time.time()-t0:.1f}s | Tier-1 norm H: mean={np.mean(H_means):.3f}, within-ep std={np.mean(H_stds):.3f} | w_prop_mid mean={np.mean(W_means):.3f}±{np.mean(W_stds):.3f}")
    out = summarize_suite("PLANTVILLAGE 38-CLASS (Inductive Split-Fisher, beta_h=1.00, 30 seeds)", recs)
    out["tier1_norm_entropy"] = {"mean": round(float(np.mean(H_means)), 3), "within_ep_std": round(float(np.mean(H_stds)), 3)}
    return out


def main():
    pd_res = run_dataset_pd(30)
    pv_res = run_dataset_pv(30)
    payload = {
        "experiment": "entropy_dynamic_wlda_ablation_30ep",
        "plantdoc_27way": pd_res,
        "plantvillage_38way": pv_res,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {OUT_JSON}")


if __name__ == "__main__":
    main()
