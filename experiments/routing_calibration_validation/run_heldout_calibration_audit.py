# -*- coding: utf-8 -*-
"""
Calibration-Disjoint 30-Episode Held-Out Evaluation (PlantVillage 8-View).
==========================================================================
Identifies the exact 50% calibration split (n=4,662) of canonical episode 0
used to fit s_cal (= 1 / 22.8438 = 0.0438) and T=0.41, and evaluates the full
30-episode 8-view deployed cascade (tau=0.90, beta_h=0.70, non-healthy fast-exit)
strictly on the disjoint 50% held-out query pool (n=4,668 minus each episode's
sampled support leaves), with zero calibration images in transductive anchors
or test queries.

Output: experiments/routing_calibration_validation/calibration_disjoint_heldout_30ep.json
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(_PROJECT_ROOT), str(_PROJECT_ROOT / "pipeline")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from pipeline.core_math import (  # noqa: E402
    S_CAL_DEFAULT,
    S_SPLIT_DEFAULT,
    apply_healthy_cost,
    cascade_route,
    fit_split_mahalanobis,
)
from pipeline.data_engine import find_healthy_indices  # noqa: E402

HERE = Path(__file__).resolve().parent
CACHE = _PROJECT_ROOT / "cache_artifacts" / "pv_novel_embeddings.pt"
PV_8V_CACHE = _PROJECT_ROOT / "cache_artifacts" / "pv_30ep_8view_support.pt"
OUT_PATH = HERE / "calibration_disjoint_heldout_30ep.json"

SEED = 42
SCALE = 20.0
W_LDA = 0.75
BETA_H = 0.70
TAU_CONF = 0.90
T1_MS = 44.01
T2_MS = 127.37


def calc_fnr(pred: np.ndarray, y: np.ndarray, healthy: list) -> float:
    diseased = ~np.isin(y, healthy)
    if not diseased.any():
        return 0.0
    return float(100.0 * np.isin(pred, healthy)[diseased].sum() / diseased.sum())


def eval_cascade_slice(t1_prob_raw, split_ind_prob, split_tr_prob, y, healthy, n_classes):
    rt = cascade_route(
        t1_prob_raw, split_tr_prob, healthy, n_classes,
        beta_h=BETA_H, tau_conf=TAU_CONF, nohf=True,
    )
    fast_mask = rt["fast_mask"]
    t1_pred = rt["t1_adj"].argmax(axis=-1)
    casc_pred = rt["casc_prob"].argmax(axis=-1)
    ind_pred = apply_healthy_cost(split_ind_prob, healthy, BETA_H).argmax(axis=-1)
    tr_pred = rt["t2_adj"].argmax(axis=-1)
    f = float(fast_mask.mean())
    return dict(
        n_queries=int(len(y)),
        cascaded_acc_pct=float(100.0 * (casc_pred == y).mean()),
        cascaded_fnr_pct=calc_fnr(casc_pred, y, healthy),
        fast_exit_pct=float(100.0 * f),
        tier1_acc_pct=float(100.0 * (t1_pred[fast_mask] == y[fast_mask]).mean()) if fast_mask.any() else None,
        stage_weighted_latency_ms=float(f * T1_MS + (1.0 - f) * T2_MS),
        split_ind_acc_pct=float(100.0 * (ind_pred == y).mean()),
        split_tr_acc_pct=float(100.0 * (tr_pred == y).mean()),
    )


def summarize(records):
    keys = [
        "n_queries",
        "cascaded_acc_pct",
        "cascaded_fnr_pct",
        "fast_exit_pct",
        "tier1_acc_pct",
        "stage_weighted_latency_ms",
        "split_ind_acc_pct",
        "split_tr_acc_pct",
    ]
    out = {}
    for k in keys:
        vals = [r[k] for r in records if r[k] is not None]
        out[k] = dict(
            mean=float(np.mean(vals)),
            std=float(np.std(vals, ddof=0)),
            min=float(np.min(vals)),
            max=float(np.max(vals)),
        )
    return out


def main():
    t0 = time.time()
    data = torch.load(CACHE, map_location="cpu", weights_only=False)
    ep_cache = torch.load(PV_8V_CACHE, map_location="cpu", weights_only=False)["episodes"]
    bio, dino = data["bio_feats"], data["dino_feats"]
    labels = data["labels"].numpy()
    text_protos = data["bio_text_protos"]
    class_names = data["novel_classes"]
    n_classes = len(class_names)
    healthy = find_healthy_indices(class_names)

    # Exact canonical episode-0 50/50 stratified split (seed=42)
    ep0 = ep_cache[0]
    qi0 = ep0["qry_idx"]
    q0_y = labels[qi0]
    rng = np.random.RandomState(SEED)
    cal_mask = np.zeros(len(q0_y), dtype=bool)
    for c in range(n_classes):
        idx = np.where(q0_y == c)[0]
        rng.shuffle(idx)
        cal_mask[idx[: len(idx) // 2]] = True

    cal_global = set(qi0[cal_mask].tolist())
    heldout_global = set(qi0[~cal_mask].tolist())
    assert len(cal_global) == 4662 and len(heldout_global) == 4668
    assert cal_global.isdisjoint(heldout_global)

    strict_heldout_eps = []
    full_stream_eps = []

    for ep_idx, ep in enumerate(ep_cache):
        sup_set = set(ep["sup_idx"].tolist())
        assert len(sup_set) == 55
        qi_full = ep["qry_idx"]
        qi_heldout = np.array([idx for idx in qi_full if idx in heldout_global], dtype=np.int64)
        assert set(qi_heldout.tolist()).isdisjoint(cal_global)
        assert set(qi_heldout.tolist()).isdisjoint(sup_set)

        # Strictly calibration-disjoint query stream (zero calibration images in anchors or test)
        sp_h = fit_split_mahalanobis(
            ep["s_bio"], ep["s_dino"], ep["s_y"], bio[qi_heldout], dino[qi_heldout],
            text_protos, n_classes, support_weight=3, max_anchors=20, conf_threshold=0.70,
            s_cal=S_CAL_DEFAULT, s_split=S_SPLIT_DEFAULT, scale=SCALE, w_lda=W_LDA,
        )
        r_h = eval_cascade_slice(
            sp_h["t1_prob_raw"], sp_h["split_ind_prob"], sp_h["split_tr_prob"],
            labels[qi_heldout], healthy, n_classes,
        )
        r_h["episode"] = ep_idx
        strict_heldout_eps.append(r_h)

        # Full-stream reference (with S24 FE measured T1/T2 latencies)
        sp_f = fit_split_mahalanobis(
            ep["s_bio"], ep["s_dino"], ep["s_y"], bio[qi_full], dino[qi_full],
            text_protos, n_classes, support_weight=3, max_anchors=20, conf_threshold=0.70,
            s_cal=S_CAL_DEFAULT, s_split=S_SPLIT_DEFAULT, scale=SCALE, w_lda=W_LDA,
        )
        r_f = eval_cascade_slice(
            sp_f["t1_prob_raw"], sp_f["split_ind_prob"], sp_f["split_tr_prob"],
            labels[qi_full], healthy, n_classes,
        )
        r_f["episode"] = ep_idx
        full_stream_eps.append(r_f)

    summary_heldout = summarize(strict_heldout_eps)
    summary_full = summarize(full_stream_eps)

    out = dict(
        date="2026-12-17",
        protocol=dict(
            dataset="PlantVillage 11-class (8-view support, 30 episodes)",
            ep0_n_support=int(len(ep0["sup_idx"])),
            ep0_n_calib=int(len(cal_global)),
            ep0_n_heldout_pool=int(len(heldout_global)),
            s_cal=float(S_CAL_DEFAULT),
            s_split=float(S_SPLIT_DEFAULT),
            beta_h=BETA_H,
            tau_conf=TAU_CONF,
            nohf=True,
            t1_ms_s24fe=T1_MS,
            t2_ms_s24fe=T2_MS,
            disjoint_guarantee="Calibration indices (n=4662) strictly excluded from both transductive anchor selection and query evaluation in every episode.",
        ),
        strict_heldout_30ep_summary=summary_heldout,
        full_stream_30ep_summary=summary_full,
        per_episode_strict_heldout=strict_heldout_eps,
        runtime_seconds=round(time.time() - t0, 2),
    )
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("=== Calibration-Disjoint Held-Out 50% Pool (30 episodes) ===")
    for k in ["n_queries", "cascaded_acc_pct", "cascaded_fnr_pct", "fast_exit_pct", "tier1_acc_pct", "stage_weighted_latency_ms", "split_ind_acc_pct", "split_tr_acc_pct"]:
        s = summary_heldout[k]
        f = summary_full[k]
        print(f"  {k:28s}: held-out {s['mean']:7.2f} +- {s['std']:5.2f}  |  full {f['mean']:7.2f} +- {f['std']:5.2f}")
    print(f"Saved -> {OUT_PATH} ({out['runtime_seconds']}s)")


if __name__ == "__main__":
    main()
