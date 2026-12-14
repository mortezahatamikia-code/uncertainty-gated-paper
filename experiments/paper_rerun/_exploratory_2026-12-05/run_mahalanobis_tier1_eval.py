# -*- coding: utf-8 -*-
"""
Evaluate replacing Tier-1 DINOv2 cosine similarity with regularized Mahalanobis
distance (from pipeline/core_math.py) across the paper's PlantDoc and PlantVillage
protocols, plus audit core_math Mahalanobis implementations.

Protocols evaluated:
  0. core_math Mahalanobis mathematical & numerical audit
  1. PlantDoc 8-view (cache_artifacts/pd_all_8view_embeddings.pt):
     - 5-way 5-shot (50 episodes): Fixed pool (w_sup=1,2) & Fresh draw (w_sup=1,2)
     - 27-way 5-shot (30 seeds): All 252 leaves & sanitized 246 leaves (w_sup=1)
     - Includes Tier-1 calibration/scale & tau diagnostic
  2. PlantVillage 11-class novel subset (plantvillage + cache_artifacts/pv_novel_embeddings.pt):
     - Single-view controlled reference (11-class 5-shot 30 ep; 5-way 5-shot 50 ep)
     - Deployed 8-view support protocol (11-class 5-shot 30 episodes on GPU,
       exact match to run_augmented_full_analysis.py + canonical ECE/AURC/Brier & tau sweep)

Output:
  experiments/paper_rerun/results/mahalanobis_tier1_eval_2026-12-05.json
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
from scipy import stats as sstats
from scipy.optimize import minimize_scalar
from sklearn.covariance import ledoit_wolf_shrinkage as sk_lw_shrinkage
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score, f1_score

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
    ledoit_wolf_shrinkage,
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

OUT_PATH = HERE / "results" / "mahalanobis_tier1_eval_2026-12-05.json"
PV_T1_MS = 59.78
PV_T2_MS = 164.52


def audit_core_math_mahalanobis() -> Dict:
    """Runs analytical and edge-case checks on core_math Mahalanobis functions."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((200, 384))
    y = np.repeat(np.arange(5), 40)

    # 1. Analytical shrinkage parity with sklearn
    means = np.stack([X[y == c].mean(0) for c in range(5)])
    res = X - means[y]
    rho_ours = ledoit_wolf_shrinkage(res, assume_centered=True)
    rho_sk = float(sk_lw_shrinkage(res, assume_centered=True))

    # 2. Full covariance vs true quadratic distance formula
    m_full = fit_mahalanobis(X, y, n_classes=5, covariance="full")
    m_diag = fit_mahalanobis(X, y, n_classes=5, covariance="diag")
    logits_f, dist_reported = score_mahalanobis(m_full, X[:10], return_details=True)

    # Exact squared Mahalanobis distance: (z - mu_c)^T P (z - mu_c)
    true_d2 = np.zeros((10, 5), dtype=np.float64)
    for i in range(10):
        for c in range(5):
            diff = X[i] - m_full.means[c]
            true_d2[i, c] = float(diff @ m_full.precision @ diff)
    z_quad = np.sum((X[:10] @ m_full.precision) * X[:10], axis=1)[:, None]
    dist_with_zquad = dist_reported + z_quad

    # 3. Comparison vs sklearn LinearDiscriminantAnalysis
    lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(X, y)
    lda_logits = X @ lda.coef_.T + lda.intercept_
    mah_logits = score_mahalanobis(m_full, X)

    # 4. Diag covariance check against explicit diagonal formula
    true_d2_diag = np.zeros((10, 5), dtype=np.float64)
    inv_diag = np.diag(m_diag.precision)
    for i in range(10):
        for c in range(5):
            diff = X[i] - m_diag.means[c]
            true_d2_diag[i, c] = float(np.sum((diff ** 2) * inv_diag))
    logits_d, dist_d_rep = score_mahalanobis(m_diag, X[:10], return_details=True)
    z_quad_d = np.sum((X[:10] ** 2) * inv_diag[None, :], axis=1)[:, None]

    # 5. Edge case: N == C (1-shot single-view)
    one_shot_err = None
    try:
        fit_mahalanobis(X[:5], np.arange(5), n_classes=5)
    except Exception as exc:
        one_shot_err = f"{type(exc).__name__}: {exc}"

    # 6. Edge case: imbalanced priors when priors=None vs uniform
    X_imb = np.vstack([X[:40], X[40:50]])
    y_imb = np.array([0] * 40 + [1] * 10)
    m_imb = fit_mahalanobis(X_imb, y_imb, n_classes=2)
    m_uni = fit_mahalanobis(X_imb, y_imb, n_classes=2, priors=np.array([0.5, 0.5]))

    return {
        "shrinkage_ours": float(rho_ours),
        "shrinkage_sklearn": rho_sk,
        "shrinkage_abs_diff": float(abs(rho_ours - rho_sk)),
        "full_cov_cond": float(np.linalg.cond(m_full.covariance)),
        "diag_cov_cond": float(np.linalg.cond(m_diag.covariance)),
        "return_details_min_reported_dist": float(dist_reported.min()),
        "return_details_min_true_d2": float(true_d2.min()),
        "return_details_missing_zquad_max_err": float(np.max(np.abs(dist_reported - true_d2))),
        "return_details_fixed_with_zquad_max_err": float(np.max(np.abs(dist_with_zquad - true_d2))),
        "diag_fixed_with_zquad_max_err": float(np.max(np.abs((dist_d_rep + z_quad_d) - true_d2_diag))),
        "vs_sklearn_lda_pred_agreement": float(np.mean(lda_logits.argmax(1) == mah_logits.argmax(1))),
        "vs_sklearn_lda_max_logit_diff": float(np.max(np.abs(lda_logits - mah_logits))),
        "one_shot_N_eq_C_behavior": one_shot_err,
        "imbalanced_priors_default": m_imb.priors.tolist(),
        "imbalanced_priors_uniform": m_uni.priors.tolist(),
        "b_diff_imbalanced_vs_uniform": (m_imb.b - m_uni.b).tolist(),
    }


def mahalanobis_tier1_probs(
    s_dino: torch.Tensor,
    s_y: torch.Tensor,
    q_dino: torch.Tensor,
    n_classes: int,
    covariance: str = "full",
    logit_scale: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Fits Tier-1 Mahalanobis on DINOv2 support embeddings and scores queries."""
    sd_np = s_dino.detach().cpu().numpy() if isinstance(s_dino, torch.Tensor) else np.asarray(s_dino)
    sy_np = s_y.detach().cpu().numpy() if isinstance(s_y, torch.Tensor) else np.asarray(s_y)
    qd_np = q_dino.detach().cpu().numpy() if isinstance(q_dino, torch.Tensor) else np.asarray(q_dino)

    priors = np.full(n_classes, 1.0 / float(n_classes), dtype=np.float64)
    model = fit_mahalanobis(sd_np, sy_np, n_classes=n_classes, covariance=covariance, priors=priors)
    logits_np = score_mahalanobis(model, qd_np, logit_scale=logit_scale)
    logits_t = torch.from_numpy(logits_np).float()
    probs_t = F.softmax(logits_t, dim=-1)
    conf_t = calculate_shannon_confidence(probs_t, n_classes)
    return logits_np, probs_t.numpy(), conf_t.numpy(), float(model.shrinkage)


def eval_split_with_mahalanobis_t1(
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
    support_weight: int,
    max_anchors: int,
    conf_threshold: Optional[float],
    t1_scale_mahal: float = 1.0,
) -> Tuple[Dict[str, Dict], Dict[str, float]]:
    """Evaluates baseline Tier-1 Cosine vs Tier-1 Mahalanobis (Full & Diag) and their cascades."""
    # Baseline Tier-1 Cosine
    dino_proto = compute_class_prototypes(s_dino, s_y, n_classes)
    bio_vis = compute_class_prototypes(s_bio, s_y, n_classes)
    bio_proto = F.normalize((1.0 - W_TEXT) * bio_vis + W_TEXT * text_protos, dim=-1)
    dl = SCALE * (q_dino @ dino_proto.t())
    bl = SCALE * (q_bio @ bio_proto.t())
    t1_cos_prob = F.softmax(dl, dim=-1)
    t1_cos_conf = calculate_shannon_confidence(t1_cos_prob, n_classes).numpy()
    t1_cos_prob_np = t1_cos_prob.numpy()

    # Static blend (0.65 bio + 0.35 dino cosine)
    blend_prob = F.softmax(W_BASE * bl + (1.0 - W_BASE) * dl, dim=-1).numpy()

    # Tier-2 Fisher+LW Inductive & Transductive
    sj = torch.cat([s_bio, s_dino], dim=-1).numpy()
    sy_np = s_y.numpy()
    qj = torch.cat([q_bio, q_dino], dim=-1)
    W, b, _ = fit_fisher_lda(sj, sy_np, device="cpu")
    ind_prob, _, text_prob = compute_fisher_ensemble_probs(
        fisher_weights=W, fisher_biases=b, joint_features=qj,
        bioclip_features=q_bio, text_prototypes=text_protos,
        scale=SCALE, w_lda=W_LDA, device="cpu",
    )
    ind_pred = ind_prob.argmax(dim=-1).numpy()
    tr_pred, tr_prob, _ = refine_transductive(
        support_features=sj, support_labels=sy_np, query_features=qj,
        initial_preds=ind_pred, confidences=ind_prob.max(dim=-1).values,
        text_prob=text_prob, n_classes=n_classes, support_weight=support_weight,
        max_anchors=max_anchors, conf_threshold=conf_threshold, device="cpu", w_lda=W_LDA,
    )
    ind_prob_np = ind_prob.numpy()
    tr_prob_np = tr_prob.numpy()

    # Tier-1 Mahalanobis Full & Diag
    mlog_f, mprob_f, mconf_f, rho_f = mahalanobis_tier1_probs(
        s_dino, s_y, q_dino, n_classes, covariance="full", logit_scale=t1_scale_mahal,
    )
    mlog_d, mprob_d, mconf_d, rho_d = mahalanobis_tier1_probs(
        s_dino, s_y, q_dino, n_classes, covariance="diag", logit_scale=t1_scale_mahal,
    )

    # Tier-1 Cosine + Mahalanobis cascades into Tier-2 Transductive
    def make_cascade(t1_p, t1_c):
        fast = t1_c >= TAU
        cp = tr_prob_np.copy()
        cp[fast] = t1_p[fast]
        return cp, float(100.0 * fast.mean())

    casc_cos_p, exit_cos = make_cascade(t1_cos_prob_np, t1_cos_conf)
    casc_mf_p, exit_mf = make_cascade(mprob_f, mconf_f)
    casc_md_p, exit_md = make_cascade(mprob_d, mconf_d)

    # Also test Mahalanobis-enhanced Static Visual Blend (0.65 bio_cos + 0.35 dino_mahal_full)
    # Kept secondary for diagnostic insight without modifying headline protocol.
    blend_m_p = F.softmax(W_BASE * bl + (1.0 - W_BASE) * torch.from_numpy(mlog_f).float(), dim=-1).numpy()

    configs = {
        "static_blend": blend_prob,
        "tier1_cosine": t1_cos_prob_np,
        "tier1_mahal_full": mprob_f,
        "tier1_mahal_diag": mprob_d,
        "fisher_inductive": ind_prob_np,
        "fisher_transductive": tr_prob_np,
        "cascaded_cosine": casc_cos_p,
        "cascaded_mahal_full": casc_mf_p,
        "cascaded_mahal_diag": casc_md_p,
        "blend_bio_plus_mahal_full": blend_m_p,
    }
    metrics = {}
    for name, pb in configs.items():
        pr = pb.argmax(axis=-1)
        metrics[name] = eval_metrics(pr, pb, q_y, healthy_idx, species_arr, n_classes)

    extras = {
        "fast_exit_cosine": exit_cos,
        "fast_exit_mahal_full": exit_mf,
        "fast_exit_mahal_diag": exit_md,
        "rho_mahal_full": rho_f,
        "rho_mahal_diag": rho_d,
        "logit_std_cosine": float(dl.numpy().std()),
        "logit_std_mahal_full": float(mlog_f.std()),
        "logit_std_mahal_diag": float(mlog_d.std()),
    }
    metrics["cascaded_cosine"]["fast_exit_pct"] = exit_cos
    metrics["cascaded_mahal_full"]["fast_exit_pct"] = exit_mf
    metrics["cascaded_mahal_diag"]["fast_exit_pct"] = exit_md
    return metrics, extras


def add_paired_block(ep_list: List[Dict], base_a: str, base_b: str) -> Dict:
    return {
        m: paired_stats(
            np.array([e[base_a][m] for e in ep_list], dtype=np.float64),
            np.array([e[base_b][m] for e in ep_list], dtype=np.float64),
            f"{base_b} minus {base_a} ({m})",
        )
        for m in ("acc", "f1", "fnr", "ece", "aurc_shannon")
    }


def run_plantdoc_protocols() -> Dict:
    """Runs PlantDoc 5-way (Fixed & Fresh, w=1,2) and 27-way 30-seed (252 & 246 leaves)."""
    pd_cache = torch.load(PD_CACHE, map_location="cpu", weights_only=False)
    classes = pd_cache["classes"]
    C_total = len(classes)
    tr_y = pd_cache["train_labels"].numpy()
    tr_bio8 = pd_cache["train_bio_8view"]
    tr_dino8 = pd_cache["train_dino_8view"]
    te_y = pd_cache["test_labels"].numpy()
    te_bio = pd_cache["test_bio"]
    te_dino = pd_cache["test_dino"]
    te_paths = pd_cache["test_paths"]
    text_protos = pd_cache["text_protos"]

    tr_idx_by_c = [np.where(tr_y == c)[0].tolist() for c in range(C_total)]
    te_idx_by_c = [np.where(te_y == c)[0].tolist() for c in range(C_total)]

    # 1. PlantDoc 5-way 5-shot (50 episodes): Fixed pool + Fresh draw, w_sup in {1, 2}
    rng_pool = random.Random(SEED)
    si_fixed = []
    for c in range(C_total):
        sh = tr_idx_by_c[c].copy()
        rng_pool.shuffle(sh)
        si_fixed.extend(sh[:K_SHOT])
    si_fixed_np = np.array(si_fixed)

    rng_fixed = random.Random(SEED)
    rng_fresh = random.Random(SEED)
    pd5_recs = {"fixed_w1": [], "fixed_w2": [], "fresh_w1": [], "fresh_w2": []}
    pd5_ex = {"fixed_w1": [], "fresh_w1": []}

    for _ in range(50):
        sampled = rng_fixed.sample(range(C_total), 5)
        cmap = {orig: loc for loc, orig in enumerate(sampled)}
        sub_classes = [classes[o] for o in sampled]
        sub_healthy = [i for i, c in enumerate(sub_classes) if c in PD_HEALTHY_NAMES]
        sub_species = np.array([species_of(c) for c in sub_classes])
        qi = np.concatenate([te_idx_by_c[o] for o in sampled])
        qy = np.array([cmap[v] for v in te_y[qi]], dtype=np.int64)

        mask_fixed = np.isin(tr_y[si_fixed_np], sampled)
        idx_fixed = si_fixed_np[mask_fixed]
        sy_fixed = torch.repeat_interleave(
            torch.tensor([cmap[int(v)] for v in tr_y[idx_fixed]], dtype=torch.long), N_VIEWS
        )
        sb_fix = tr_bio8[idx_fixed].reshape(-1, 512)
        sd_fix = tr_dino8[idx_fixed].reshape(-1, 384)

        for key, w_sup in (("fixed_w1", 1), ("fixed_w2", 2)):
            met, ex = eval_split_with_mahalanobis_t1(
                sb_fix, sd_fix, sy_fixed, te_bio[qi], te_dino[qi], qy,
                text_protos[sampled], 5, sub_healthy, sub_species,
                support_weight=w_sup, max_anchors=2, conf_threshold=None,
            )
            pd5_recs[key].append(met)
            if key == "fixed_w1":
                pd5_ex[key].append(ex)

        si_ep, sy_ep = [], []
        for o in sampled:
            sh = tr_idx_by_c[o].copy()
            rng_fresh.shuffle(sh)
            si_ep.extend(sh[:K_SHOT])
            sy_ep.extend([cmap[o]] * K_SHOT)
        si_ep_np = np.array(si_ep)
        sb_fr = tr_bio8[si_ep_np].reshape(-1, 512)
        sd_fr = tr_dino8[si_ep_np].reshape(-1, 384)
        sy_fr = torch.repeat_interleave(torch.tensor(sy_ep, dtype=torch.long), N_VIEWS)

        for key, w_sup in (("fresh_w1", 1), ("fresh_w2", 2)):
            met, ex = eval_split_with_mahalanobis_t1(
                sb_fr, sd_fr, sy_fr, te_bio[qi], te_dino[qi], qy,
                text_protos[sampled], 5, sub_healthy, sub_species,
                support_weight=w_sup, max_anchors=2, conf_threshold=None,
            )
            pd5_recs[key].append(met)
            if key == "fresh_w1":
                pd5_ex[key].append(ex)

    pd5_out = {}
    for k, ep_list in pd5_recs.items():
        summ = summarize_episodes(ep_list)
        summ["paired"] = {
            "t1_mahal_full_vs_cosine": add_paired_block(ep_list, "tier1_cosine", "tier1_mahal_full"),
            "t1_mahal_diag_vs_cosine": add_paired_block(ep_list, "tier1_cosine", "tier1_mahal_diag"),
            "casc_mahal_full_vs_casc_cos": add_paired_block(ep_list, "cascaded_cosine", "cascaded_mahal_full"),
            "casc_mahal_full_vs_static_blend": add_paired_block(ep_list, "static_blend", "cascaded_mahal_full"),
            "t1_mahal_full_vs_static_blend": add_paired_block(ep_list, "static_blend", "tier1_mahal_full"),
        }
        pd5_out[k] = summ
    for k, ex_list in pd5_ex.items():
        pd5_out[k]["extras_mean"] = {ek: float(np.mean([e[ek] for e in ex_list])) for ek in ex_list[0]}

    # 2. PlantDoc 27-way 30-seed stress test (252 and clean 246 leaves)
    rows = list(csv.DictReader(open(MANIFEST_CSV, encoding="utf-8")))
    train_md5s = {r["md5"] for r in rows if r["split"] == "train"}
    dup_rels = {r["relative_path"] for r in rows if r["split"] == "test" and r["md5"] in train_md5s}
    te_rels = [str(Path(p).relative_to(ROOT / "plantdoc")) for p in te_paths]
    clean_mask = np.array([rel not in dup_rels for rel in te_rels], dtype=bool)
    healthy_idx = [i for i, c in enumerate(classes) if c in PD_HEALTHY_NAMES]
    species_arr = np.array([species_of(c) for c in classes])

    pd27_recs, pd27_clean, pd27_ex = [], [], []
    for ep in range(N_SEEDS):
        rng = random.Random(SEED + ep * 17)
        si = []
        for c in range(C_total):
            sh = tr_idx_by_c[c].copy()
            rng.shuffle(sh)
            si.extend(sh[:K_SHOT])
        si_np = np.array(si)
        sb = tr_bio8[si_np].reshape(-1, 512)
        sd = tr_dino8[si_np].reshape(-1, 384)
        sy = torch.repeat_interleave(torch.tensor(tr_y[si_np], dtype=torch.long), N_VIEWS)

        met_252, ex = eval_split_with_mahalanobis_t1(
            sb, sd, sy, te_bio, te_dino, te_y,
            text_protos, C_total, healthy_idx, species_arr,
            support_weight=1, max_anchors=2, conf_threshold=None,
        )
        met_246, _ = eval_split_with_mahalanobis_t1(
            sb, sd, sy, te_bio[clean_mask], te_dino[clean_mask], te_y[clean_mask],
            text_protos, C_total, healthy_idx, species_arr,
            support_weight=1, max_anchors=2, conf_threshold=None,
        )
        pd27_recs.append(met_252)
        pd27_clean.append(met_246)
        pd27_ex.append(ex)

    pd27_252 = summarize_episodes(pd27_recs)
    pd27_252["paired"] = {
        "t1_mahal_full_vs_cosine": add_paired_block(pd27_recs, "tier1_cosine", "tier1_mahal_full"),
        "t1_mahal_diag_vs_cosine": add_paired_block(pd27_recs, "tier1_cosine", "tier1_mahal_diag"),
        "casc_mahal_full_vs_casc_cos": add_paired_block(pd27_recs, "cascaded_cosine", "cascaded_mahal_full"),
        "casc_mahal_full_vs_static_blend": add_paired_block(pd27_recs, "static_blend", "cascaded_mahal_full"),
    }
    pd27_252["extras_mean"] = {ek: float(np.mean([e[ek] for e in pd27_ex])) for ek in pd27_ex[0]}
    pd27_246 = summarize_episodes(pd27_clean)

    return {
        "plantdoc_5way_50ep": pd5_out,
        "plantdoc_27way_30seed_252": pd27_252,
        "plantdoc_27way_30seed_246": pd27_246,
    }


def run_plantvillage_single_view() -> Dict:
    """Runs PlantVillage single-view controlled comparisons (11-class 30 ep & 5-way 5-shot 50 ep)."""
    pv = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    all_bio = pv["bio_feats"]
    all_dino = pv["dino_feats"]
    all_y = pv["labels"].numpy()
    classes = pv["novel_classes"]
    text_protos = pv["bio_text_protos"]
    n_classes = len(classes)
    healthy_idx = [i for i, c in enumerate(classes) if "healthy" in c.lower()]
    species_arr = np.array([c.split("___")[0].lower() for c in classes])

    # R1: 11-class 5-shot 30 episodes
    ep_11 = []
    for ep in range(30):
        rng = random.Random(SEED + ep * 17)
        sup_idx, qry_idx = [], []
        for c in range(n_classes):
            ci = np.where(all_y == c)[0].tolist()
            rng.shuffle(ci)
            sup_idx.extend(ci[:5])
            qry_idx.extend(ci[5:])
        met, _ = eval_split_with_mahalanobis_t1(
            all_bio[sup_idx], all_dino[sup_idx], torch.tensor(all_y[sup_idx], dtype=torch.long),
            all_bio[qry_idx], all_dino[qry_idx], all_y[qry_idx],
            text_protos, n_classes, healthy_idx, species_arr,
            support_weight=3, max_anchors=20, conf_threshold=0.70,
        )
        ep_11.append(met)

    res_11 = summarize_episodes(ep_11)
    res_11["paired"] = {
        "t1_mahal_full_vs_cosine": add_paired_block(ep_11, "tier1_cosine", "tier1_mahal_full"),
        "t1_mahal_diag_vs_cosine": add_paired_block(ep_11, "tier1_cosine", "tier1_mahal_diag"),
        "casc_mahal_full_vs_casc_cos": add_paired_block(ep_11, "cascaded_cosine", "cascaded_mahal_full"),
    }

    # R2: 5-way 5-shot 50 episodes (matches run_controlled_baselines.py R2 K=5)
    rng_5 = random.Random(SEED)
    ep_5 = []
    for _ in range(50):
        sampled = rng_5.sample(range(n_classes), 5)
        cmap = {orig: loc for loc, orig in enumerate(sampled)}
        sub_classes = [classes[o] for o in sampled]
        sub_healthy = [i for i, c in enumerate(sub_classes) if "healthy" in c.lower()]
        sub_species = np.array([c.split("___")[0].lower() for c in sub_classes])
        sup_idx, qry_idx, sy_list, qy_list = [], [], [], []
        for o in sampled:
            ci = np.where(all_y == o)[0].tolist()
            rng_5.shuffle(ci)
            sup_idx.extend(ci[:5])
            qry_idx.extend(ci[5:])
            sy_list.extend([cmap[o]] * 5)
            qy_list.extend([cmap[o]] * (len(ci) - 5))
        met, _ = eval_split_with_mahalanobis_t1(
            all_bio[sup_idx], all_dino[sup_idx], torch.tensor(sy_list, dtype=torch.long),
            all_bio[qry_idx], all_dino[qry_idx], np.array(qy_list, dtype=np.int64),
            text_protos[sampled], 5, sub_healthy, sub_species,
            support_weight=3, max_anchors=20, conf_threshold=0.70,
        )
        ep_5.append(met)

    res_5 = summarize_episodes(ep_5)
    res_5["paired"] = {
        "t1_mahal_full_vs_cosine": add_paired_block(ep_5, "tier1_cosine", "tier1_mahal_full"),
        "casc_mahal_full_vs_casc_cos": add_paired_block(ep_5, "cascaded_cosine", "cascaded_mahal_full"),
    }

    return {"pv_11class_5shot_30ep_1view": res_11, "pv_5way_5shot_50ep_1view": res_5}


def run_plantvillage_8view_gpu() -> Dict:
    """Runs deployed 8-view PlantVillage 30-episode evaluation on GPU, matching run_augmented_full_analysis.py."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    models = load_backbones(device)
    aug_bio = build_augmentation_pipeline(*extract_norm_stats(models.bioclip_transforms))
    aug_dino = build_augmentation_pipeline(models.dino_config["mean"], models.dino_config["std"])

    pv = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    classes = pv["novel_classes"]
    n_classes = len(classes)
    text_protos = pv["bio_text_protos"]
    all_bio = pv["bio_feats"]
    all_dino = pv["dino_feats"]
    all_y = pv["labels"].numpy()
    paths = pv["paths"]
    healthy_idx = [i for i, c in enumerate(classes) if "healthy" in c.lower()]
    species_arr = np.array([c.split("___")[0].lower() for c in classes])

    def extract_8view(sup_paths: List[str]) -> Tuple[torch.Tensor, torch.Tensor]:
        b_all, d_all = [], []
        for i, p in enumerate(sup_paths):
            torch.manual_seed(SEED + 10_000 + i)
            img = Image.open(p).convert("RGB")
            b_views = [models.bioclip_transforms(img)]
            d_views = [models.dino_transforms(img)]
            for _ in range(N_VIEWS - 1):
                b_views.append(aug_bio(img))
                d_views.append(aug_dino(img))
            b_all.extend(b_views)
            d_all.extend(d_views)
        bo, do = [], []
        with torch.no_grad():
            for i in range(0, len(b_all), 64):
                bt = torch.stack(b_all[i:i + 64]).to(device)
                dt = torch.stack(d_all[i:i + 64]).to(device)
                bo.append(F.normalize(models.bioclip_model.encode_image(bt), dim=-1).cpu())
                do.append(F.normalize(models.dino_model(dt), dim=-1).cpu())
        return torch.cat(bo), torch.cat(do)

    ep_recs, ep_extras = [], []
    # Also record canonical ep=0 temperature scaling & tau sweep for Tier-1 Cosine vs Mahal Full/Diag
    ep0_diag = {}

    for ep in range(30):
        rng = random.Random(SEED + ep * 17)
        sup_idx, qry_idx = [], []
        for c in range(n_classes):
            ci = np.where(all_y == c)[0].tolist()
            rng.shuffle(ci)
            sup_idx.extend(ci[:5])
            qry_idx.extend(ci[5:])

        sb, sd = extract_8view([paths[i] for i in sup_idx])
        sy = torch.tensor(np.repeat(all_y[sup_idx], N_VIEWS), dtype=torch.long)
        qb, qd, qy = all_bio[qry_idx], all_dino[qry_idx], all_y[qry_idx]

        met, ex = eval_split_with_mahalanobis_t1(
            sb, sd, sy, qb, qd, qy,
            text_protos, n_classes, healthy_idx, species_arr,
            support_weight=3, max_anchors=20, conf_threshold=0.70,
        )
        # Estimate effective stream latency for each Tier-1 cascade
        for cname, ekey in (
            ("cascaded_cosine", "fast_exit_cosine"),
            ("cascaded_mahal_full", "fast_exit_mahal_full"),
            ("cascaded_mahal_diag", "fast_exit_mahal_diag"),
        ):
            fe = ex[ekey] / 100.0
            met[cname]["latency_ms"] = float(fe * PV_T1_MS + (1.0 - fe) * PV_T2_MS)
        ep_recs.append(met)
        ep_extras.append(ex)

        if ep == 0:
            # Canonical ep=0 threshold sweep & temperature scaling diagnostic
            dino_proto = compute_class_prototypes(sd, sy, n_classes)
            dl_np = (SCALE * (qd @ dino_proto.t())).numpy()
            ml_f, _, _, _ = mahalanobis_tier1_probs(sd, sy, qd, n_classes, "full", 1.0)
            ml_d, _, _, _ = mahalanobis_tier1_probs(sd, sy, qd, n_classes, "diag", 1.0)

            sj = torch.cat([sb, sd], dim=-1).numpy()
            sy_np = sy.numpy()
            qj = torch.cat([qb, qd], dim=-1)
            W, b, _ = fit_fisher_lda(sj, sy_np, device="cpu")
            ind_prob, _, text_prob = compute_fisher_ensemble_probs(
                fisher_weights=W, fisher_biases=b, joint_features=qj,
                bioclip_features=qb, text_prototypes=text_protos,
                scale=SCALE, w_lda=W_LDA, device="cpu",
            )
            ind_pred = ind_prob.argmax(-1).numpy()
            _, tr_prob, _ = refine_transductive(
                support_features=sj, support_labels=sy_np, query_features=qj,
                initial_preds=ind_pred, confidences=ind_prob.max(-1).values,
                text_prob=text_prob, n_classes=n_classes, support_weight=3,
                max_anchors=20, conf_threshold=0.70, device="cpu", w_lda=W_LDA,
            )
            tr_p_np = tr_prob.numpy()

            # 50% calibration split for temperature scaling
            rng_cal = np.random.RandomState(SEED)
            cal_mask = np.zeros(len(qy), dtype=bool)
            for c in range(n_classes):
                idx_c = np.where(qy == c)[0]
                rng_cal.shuffle(idx_c)
                cal_mask[idx_c[:len(idx_c) // 2]] = True
            test_mask = ~cal_mask
            yt = torch.as_tensor(qy, dtype=torch.long)

            def fit_t_and_sweep(logits_np: np.ndarray, tag: str) -> Dict:
                lt = torch.from_numpy(logits_np).float()
                def nll(T):
                    p = F.softmax(lt / T, dim=-1)[cal_mask]
                    return F.nll_loss(torch.log(p + 1e-12), yt[cal_mask]).item()
                T_opt = float(minimize_scalar(nll, bounds=(0.05, 10.0), method="bounded").x)
                raw_p = F.softmax(lt, dim=-1).numpy()
                ts_p = F.softmax(lt / T_opt, dim=-1).numpy()
                ts_c = calculate_shannon_confidence(torch.from_numpy(ts_p), n_classes).numpy()
                raw_c = calculate_shannon_confidence(torch.from_numpy(raw_p), n_classes).numpy()

                sweep = {}
                for tau_v in (0.10, 0.20, 0.35, 0.50):
                    # raw logits cascade
                    f_raw = raw_c >= tau_v
                    cp_raw = tr_p_np.copy(); cp_raw[f_raw] = raw_p[f_raw]
                    # temp-scaled logits cascade
                    f_ts = ts_c >= tau_v
                    cp_ts = tr_p_np.copy(); cp_ts[f_ts] = ts_p[f_ts]
                    sweep[str(tau_v)] = {
                        "raw_fast_pct": float(100.0 * f_raw.mean()),
                        "raw_t1_accepted_acc": float(100.0 * np.mean(raw_p.argmax(-1)[f_raw] == qy[f_raw])) if f_raw.any() else None,
                        "raw_casc_acc": float(100.0 * np.mean(cp_raw.argmax(-1) == qy)),
                        "ts_fast_pct": float(100.0 * f_ts.mean()),
                        "ts_t1_accepted_acc": float(100.0 * np.mean(ts_p.argmax(-1)[f_ts] == qy[f_ts])) if f_ts.any() else None,
                        "ts_casc_acc": float(100.0 * np.mean(cp_ts.argmax(-1) == qy)),
                    }
                return {
                    "T_opt": T_opt,
                    "raw": eval_metrics(raw_p.argmax(-1), raw_p, qy, healthy_idx, species_arr, n_classes),
                    "ts_heldout": eval_metrics(ts_p[test_mask].argmax(-1), ts_p[test_mask], qy[test_mask], healthy_idx, species_arr, n_classes),
                    "tau_sweep": sweep,
                }

            ep0_diag = {
                "tier1_cosine": fit_t_and_sweep(dl_np, "cos"),
                "tier1_mahal_full": fit_t_and_sweep(ml_f, "mahal_full"),
                "tier1_mahal_diag": fit_t_and_sweep(ml_d, "mahal_diag"),
            }

        if (ep + 1) % 5 == 0 or ep == 0:
            print(
                f"  [PV 8-view ep {ep+1:02d}/30] T1_cos={met['tier1_cosine']['acc']:.2f}% "
                f"T1_mahal_full={met['tier1_mahal_full']['acc']:.2f}% "
                f"T1_mahal_diag={met['tier1_mahal_diag']['acc']:.2f}% | "
                f"Casc_cos={met['cascaded_cosine']['acc']:.2f}% (exit {ex['fast_exit_cosine']:.1f}%) "
                f"Casc_mf={met['cascaded_mahal_full']['acc']:.2f}% (exit {ex['fast_exit_mahal_full']:.1f}%)",
                flush=True,
            )

    summ = summarize_episodes(ep_recs)
    summ["paired"] = {
        "t1_mahal_full_vs_cosine": add_paired_block(ep_recs, "tier1_cosine", "tier1_mahal_full"),
        "t1_mahal_diag_vs_cosine": add_paired_block(ep_recs, "tier1_cosine", "tier1_mahal_diag"),
        "casc_mahal_full_vs_casc_cos": add_paired_block(ep_recs, "cascaded_cosine", "cascaded_mahal_full"),
        "casc_mahal_diag_vs_casc_cos": add_paired_block(ep_recs, "cascaded_cosine", "cascaded_mahal_diag"),
        "casc_mahal_full_vs_tr896": add_paired_block(ep_recs, "fisher_transductive", "cascaded_mahal_full"),
    }
    summ["extras_mean"] = {ek: float(np.mean([e[ek] for e in ep_extras])) for ek in ep_extras[0]}
    summ["ep0_calibration_and_tau_sweep"] = ep0_diag
    return summ


def main():
    t0 = time.time()
    print("[1/4] Auditing core_math Mahalanobis implementations...", flush=True)
    audit = audit_core_math_mahalanobis()
    print(json.dumps(audit, indent=2), flush=True)

    print("[2/4] Running PlantDoc protocols (8-view cache: 5-way Fixed/Fresh + 27-way 30-seed)...", flush=True)
    t_pd = time.time()
    pd_res = run_plantdoc_protocols()
    print(f"  [PlantDoc done in {time.time() - t_pd:.1f}s]", flush=True)

    print("[3/4] Running PlantVillage single-view controlled protocols...", flush=True)
    t_pv1 = time.time()
    pv_1v = run_plantvillage_single_view()
    print(f"  [PV 1-view done in {time.time() - t_pv1:.1f}s]", flush=True)

    print("[4/4] Running PlantVillage deployed 8-view protocol (30 episodes on GPU)...", flush=True)
    t_pv8 = time.time()
    pv_8v = run_plantvillage_8view_gpu()
    print(f"  [PV 8-view done in {time.time() - t_pv8:.1f}s]", flush=True)

    payload = {
        "date": "2026-12-05",
        "core_math_audit": audit,
        "plantdoc": pd_res,
        "plantvillage_1view": pv_1v,
        "plantvillage_8view": pv_8v,
        "total_runtime_seconds": round(time.time() - t0, 1),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[OK] Saved {OUT_PATH} (total {time.time() - t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
