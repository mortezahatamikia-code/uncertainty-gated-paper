# -*- coding: utf-8 -*-
"""
Comprehensive Static Blend vs. BioDINO-Edge (Fisher + Ledoit-Wolf) Comparison
& 50-Episode PlantDoc 27-Way Stress Test.
================================================================================
Evaluates Static Blend (0.65 * BioCLIP_logits + 0.35 * DINOv2_logits) against
BioDINO-Edge Inductive (Fisher-LDA + Text) and Transductive (+ Soft-Anchored
Recalibration) across EVERY metric and benchmark used in the manuscript:
  1. PlantVillage 11-class 5-shot (30 Monte Carlo episodes, single-view ref)
  2. PlantVillage 11-class canonical single run (raw 5-shot & 8-view aug)
  3. PlantVillage 5-way K-shot ladder (K in {1, 5, 10, 15}, 50 episodes each)
  4. PlantVillage streaming / batch-size independence (8 episodes x 600 queries)
  5. PlantDoc 27-way 5-shot stress test — 50 Monte Carlo episodes (135 support
     leaves resampled per episode, 8-view support expansion, 252 test queries)
  6. PlantDoc 5-way 5-shot episodic (50 episodes, both shared seed-42 support
     pool matching the paper pipeline and fresh per-episode support draws)

Metrics computed per method & regime:
  - Top-1 Accuracy (Mean +/- Std, 95% CI, Peak, Min, Median, IQR)
  - Macro F1-Score (Mean +/- Std)
  - Clinical False-Negative Rate (FNR: diseased -> healthy)
  - Cross-Species Confusion Rate (%)
  - Calibration: ECE (10 equal-width bins, %), MCE (%)
  - Selective Risk: AURC via max-prob and via Shannon margin-entropy C(x) (%)
  - Paired statistical tests (paired t-test, Wilcoxon, W/L/T, Cohen's dz)
  - CPU algebraic adaptation + scoring latency (ms)

Does NOT modify any manuscript (.tex) or existing result files.
Outputs:
  - experiments/paper_rerun/results/static_blend_vs_fisher_and_plantdoc50ep_2026-11-29.json
  - experiments/paper_rerun/results/static_blend_vs_fisher_summary_2026-11-29.md
"""

import json
import os
import random
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import scipy.linalg as la
import torch
import torch.nn.functional as F
from PIL import Image
from scipy import stats as sstats
from sklearn.covariance import LedoitWolf
from sklearn.metrics import accuracy_score, f1_score

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "pipeline")):
    if p not in sys.path:
        sys.path.insert(0, p)

from pipeline.biodino_edge_pipeline import (  # noqa: E402
    build_text_prototypes,
    extract_support_features,
    load_backbones,
)
from pipeline.core_math import (  # noqa: E402
    calculate_shannon_confidence,
    compute_class_prototypes,
    compute_fisher_ensemble_probs,
    fit_fisher_lda,
    refine_transductive,
)
from pipeline.data_engine import (  # noqa: E402
    build_augmentation_pipeline,
    extract_norm_stats,
    find_healthy_indices,
    load_plantvillage,
    resolve_plantdoc_paths,
)
from pipeline.taxonomic_prompts import PLANTDOC_TAXONOMIC_PROMPTS  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PV_CACHE = ROOT / "cache_artifacts" / "pv_novel_embeddings.pt"
PD_CACHE = ROOT / "cache_artifacts" / "pd_all_8view_embeddings.pt"

SEED = 42
K_SHOT = 5
SCALE = 20.0
W_TEXT = 0.20
W_BASE = 0.65
W_LDA = 0.75
TAU = 0.35
N_VIEWS = 8

PD_HEALTHY_NAMES = {
    "Apple_leaf", "Bell_pepper_leaf", "Blueberry_leaf", "Cherry_leaf",
    "Peach_leaf", "Raspberry_leaf", "Soyabean_leaf", "Strawberry_leaf",
    "Tomato_leaf", "grape_leaf",
}


def species_of(name: str, dataset: str) -> str:
    if dataset == "plantvillage":
        return name.split("___")[0].lower()
    if name.startswith("Bell_pepper"):
        return "bell_pepper"
    return name.split("_")[0].lower()


def bin_stats(conf: np.ndarray, correct: np.ndarray, n_bins: int = 10) -> Tuple[float, float]:
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece, mce = 0.0, 0.0
    n_total = len(conf)
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (conf > lo) & (conf <= hi) if i > 0 else (conf >= lo) & (conf <= hi)
        n = int(mask.sum())
        if n == 0:
            continue
        gap = abs(float(correct[mask].mean()) - float(conf[mask].mean()))
        ece += gap * n / n_total
        mce = max(mce, gap)
    return 100.0 * ece, 100.0 * mce


def aurc_score(scores: np.ndarray, correct: np.ndarray) -> float:
    order = np.argsort(-scores)
    cs = correct[order].astype(np.float64)
    k = np.arange(1, len(cs) + 1)
    risks = 1.0 - np.cumsum(cs) / k
    return float(100.0 * risks.mean())


def evaluate_predictions(
    preds: np.ndarray,
    probs: torch.Tensor,
    targets: np.ndarray,
    healthy_idx: List[int],
    species_arr: np.ndarray,
    n_classes: int,
) -> Dict[str, Optional[float]]:
    acc = float(accuracy_score(targets, preds) * 100.0)
    f1 = float(f1_score(targets, preds, average="macro", zero_division=0) * 100.0)

    diseased_mask = ~np.isin(targets, healthy_idx)
    fnr: Optional[float] = None
    if diseased_mask.sum() > 0:
        fnr = float(np.isin(preds, healthy_idx)[diseased_mask].sum() / diseased_mask.sum() * 100.0)

    cross = float((species_arr[targets] != species_arr[preds]).mean() * 100.0)

    probs_np = probs.detach().cpu().numpy()
    max_p = probs_np.max(axis=-1)
    correct = (preds == targets).astype(np.float64)
    ece, mce = bin_stats(max_p, correct)
    aurc_maxp = aurc_score(max_p, correct)
    shannon_c = calculate_shannon_confidence(probs.detach().cpu(), n_classes).numpy()
    aurc_shannon = aurc_score(shannon_c, correct)

    return {
        "acc": acc,
        "f1": f1,
        "fnr": fnr,
        "cross_species": cross,
        "ece": ece,
        "mce": mce,
        "aurc_maxp": aurc_maxp,
        "aurc_shannon": aurc_shannon,
    }


def fit_fisher_robust(X: np.ndarray, y: np.ndarray) -> Tuple[torch.Tensor, torch.Tensor]:
    """Ledoit-Wolf Fisher-LDA with data-driven ridge floor for the N == C (1-shot) limit."""
    n = X.shape[0]
    C = len(np.unique(y))
    if n > C:
        W, b, _ = fit_fisher_lda(X, y, device="cpu")
        return W, b
    classes = np.unique(y)
    means = np.stack([X[y == c].mean(0) for c in classes])
    Xc = X - means[np.searchsorted(classes, y)]
    S = LedoitWolf().fit(Xc).covariance_
    p = X.shape[1]
    ridge = max(float(np.trace(S)) / p, float(np.var(X, axis=0).mean()), 1e-6)
    Sigma = S + ridge * np.eye(p)
    L = la.cholesky(Sigma, lower=True)
    SiM = la.cho_solve((L, True), means.T)
    prior = np.array([(y == c).mean() for c in classes])
    b = -0.5 * np.einsum("cd,dc->c", means, SiM) + np.log(prior + 1e-12)
    return torch.tensor(SiM.T, dtype=torch.float32), torch.tensor(b, dtype=torch.float32)


def run_methods_on_split(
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
    support_weight: int = 3,
    max_anchors: int = 20,
    conf_threshold: Optional[float] = 0.70,
    include_extras: bool = False,
) -> Dict[str, Dict[str, Optional[float]]]:
    """Runs Static Blend, Fisher Inductive, Fisher Transductive (and optionally single-branch/cascade)."""
    dino_proto = compute_class_prototypes(s_dino, s_y, n_classes)
    bio_vis_proto = compute_class_prototypes(s_bio, s_y, n_classes)
    bio_proto = F.normalize((1.0 - W_TEXT) * bio_vis_proto + W_TEXT * text_protos, dim=-1)

    dino_logits = SCALE * (q_dino @ dino_proto.t())
    bio_logits = SCALE * (q_bio @ bio_proto.t())
    blend_logits = W_BASE * bio_logits + (1.0 - W_BASE) * dino_logits
    blend_probs = F.softmax(blend_logits, dim=-1)
    blend_pred = blend_logits.argmax(dim=-1).numpy()

    s_joint = torch.cat([s_bio, s_dino], dim=-1).numpy()
    s_y_np = s_y.numpy()
    q_joint = torch.cat([q_bio, q_dino], dim=-1)

    W, b = fit_fisher_robust(s_joint, s_y_np)
    ind_prob, _, text_prob = compute_fisher_ensemble_probs(
        fisher_weights=W,
        fisher_biases=b,
        joint_features=q_joint,
        bioclip_features=q_bio,
        text_prototypes=text_protos,
        scale=SCALE,
        w_lda=W_LDA,
        device="cpu",
    )
    ind_pred = ind_prob.argmax(dim=-1).numpy()

    tr_pred, tr_prob, _ = refine_transductive(
        support_features=s_joint,
        support_labels=s_y_np,
        query_features=q_joint,
        initial_preds=ind_pred,
        confidences=ind_prob.max(dim=-1).values,
        text_prob=text_prob,
        n_classes=n_classes,
        support_weight=support_weight,
        max_anchors=max_anchors,
        conf_threshold=conf_threshold,
        device="cpu",
        w_lda=W_LDA,
    )

    out = {
        "static_blend": evaluate_predictions(blend_pred, blend_probs, q_y, healthy_idx, species_arr, n_classes),
        "fisher_inductive": evaluate_predictions(ind_pred, ind_prob, q_y, healthy_idx, species_arr, n_classes),
        "fisher_transductive": evaluate_predictions(tr_pred, tr_prob, q_y, healthy_idx, species_arr, n_classes),
    }

    if include_extras:
        text_logits = SCALE * (q_bio @ text_protos.t())
        t1_prob = F.softmax(dino_logits, dim=-1)
        t1_conf = calculate_shannon_confidence(t1_prob, n_classes)
        fast_mask = (t1_conf >= TAU).numpy()

        casc_prob = tr_prob.clone()
        casc_prob[fast_mask] = t1_prob[fast_mask]
        casc_pred = casc_prob.argmax(dim=-1).numpy()

        out["text_only"] = evaluate_predictions(
            text_logits.argmax(dim=-1).numpy(), F.softmax(text_logits, dim=-1), q_y, healthy_idx, species_arr, n_classes
        )
        out["dino_only"] = evaluate_predictions(
            dino_logits.argmax(dim=-1).numpy(), t1_prob, q_y, healthy_idx, species_arr, n_classes
        )
        out["bio_only"] = evaluate_predictions(
            bio_logits.argmax(dim=-1).numpy(), F.softmax(bio_logits, dim=-1), q_y, healthy_idx, species_arr, n_classes
        )
        out["cascaded_edge"] = evaluate_predictions(
            casc_pred, casc_prob, q_y, healthy_idx, species_arr, n_classes
        )
        out["cascaded_edge"]["fast_exit_pct"] = float(100.0 * fast_mask.mean())

    return out


def summarize_episodes(ep_records: List[Dict[str, Dict[str, Optional[float]]]]) -> Dict:
    methods = list(ep_records[0].keys())
    metrics = list(ep_records[0][methods[0]].keys())
    summary = {}
    n = len(ep_records)
    for m in methods:
        summary[m] = {}
        for k in metrics:
            vals = np.array([e[m][k] for e in ep_records if e[m][k] is not None], dtype=np.float64)
            if len(vals) == 0:
                summary[m][k] = None
                continue
            mean = float(vals.mean())
            std_pop = float(vals.std(ddof=0))
            std_samp = float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
            ci95 = float(1.96 * std_pop / np.sqrt(len(vals)))
            q25, med, q75 = np.percentile(vals, [25, 50, 75])
            summary[m][k] = {
                "mean": mean,
                "std": std_pop,
                "std_sample": std_samp,
                "ci95": [mean - ci95, mean + ci95],
                "min": float(vals.min()),
                "max": float(vals.max()),
                "median": float(med),
                "iqr": float(q75 - q25),
                "n": int(len(vals)),
            }
    return {"n_episodes": n, "summary": summary}


def paired_comparison(
    ep_records: List[Dict], method_a: str, method_b: str, metric: str = "acc"
) -> Dict:
    """Paired stats for (method_b - method_a) across episodes."""
    a = np.array([e[method_a][metric] for e in ep_records], dtype=np.float64)
    b = np.array([e[method_b][metric] for e in ep_records], dtype=np.float64)
    diff = b - a
    n = len(diff)
    sd = float(diff.std(ddof=1))
    t_val, p_t = sstats.ttest_rel(b, a)
    try:
        w_val, p_w = sstats.wilcoxon(b, a)
    except ValueError:
        w_val, p_w = float("nan"), float("nan")
    ci = float(sstats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)) if n > 1 else 0.0
    return {
        "pair": f"{method_b} minus {method_a}",
        "metric": metric,
        "n": n,
        "mean_a": float(a.mean()),
        "mean_b": float(b.mean()),
        "mean_diff_pp": float(diff.mean()),
        "std_diff_pp": sd,
        "ci95_diff_pp": [float(diff.mean() - ci), float(diff.mean() + ci)],
        "paired_t": float(t_val),
        "paired_p": float(p_t),
        "wilcoxon_w": float(w_val),
        "wilcoxon_p": float(p_w),
        "wins_b": int((diff > 0).sum()),
        "losses_b": int((diff < 0).sum()),
        "ties": int((diff == 0).sum()),
        "cohens_dz": float(diff.mean() / sd) if sd > 0 else float("inf"),
    }


def benchmark_algebra_cpu_ms(
    s_bio: torch.Tensor,
    s_dino: torch.Tensor,
    s_y: torch.Tensor,
    q_bio: torch.Tensor,
    q_dino: torch.Tensor,
    text_protos: torch.Tensor,
    n_classes: int,
    n_iters: int = 20,
) -> Dict[str, float]:
    """Benchmarks algebraic fit + query scoring time on CPU (excluding backbone forward)."""
    s_joint = torch.cat([s_bio, s_dino], dim=-1).numpy()
    s_y_np = s_y.numpy()
    q_joint = torch.cat([q_bio, q_dino], dim=-1)

    t_sb_fit, t_sb_pred = [], []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        dp = compute_class_prototypes(s_dino, s_y, n_classes)
        bp = F.normalize((1.0 - W_TEXT) * compute_class_prototypes(s_bio, s_y, n_classes) + W_TEXT * text_protos, dim=-1)
        t1 = time.perf_counter()
        _ = (W_BASE * (SCALE * (q_bio @ bp.t())) + (1.0 - W_BASE) * (SCALE * (q_dino @ dp.t()))).argmax(-1)
        t2 = time.perf_counter()
        t_sb_fit.append((t1 - t0) * 1000.0)
        t_sb_pred.append((t2 - t1) * 1000.0)

    t_fi_fit, t_fi_pred = [], []
    for _ in range(n_iters):
        t0 = time.perf_counter()
        W, b, _ = fit_fisher_lda(s_joint, s_y_np, device="cpu")
        t1 = time.perf_counter()
        _, _, _ = compute_fisher_ensemble_probs(
            fisher_weights=W, fisher_biases=b, joint_features=q_joint,
            bioclip_features=q_bio, text_prototypes=text_protos,
            scale=SCALE, w_lda=W_LDA, device="cpu",
        )
        t2 = time.perf_counter()
        t_fi_fit.append((t1 - t0) * 1000.0)
        t_fi_pred.append((t2 - t1) * 1000.0)

    return {
        "n_support": int(len(s_y)),
        "n_queries": int(len(q_bio)),
        "static_blend_fit_ms": float(np.mean(t_sb_fit)),
        "static_blend_score_ms": float(np.mean(t_sb_pred)),
        "fisher_inductive_fit_ms": float(np.mean(t_fi_fit)),
        "fisher_inductive_score_ms": float(np.mean(t_fi_pred)),
    }


def load_or_build_plantdoc_cache(device: torch.device) -> Dict:
    """Extracts and caches 8-view train + 1-view test embeddings for ALL PlantDoc images."""
    if PD_CACHE.exists():
        print(f"[*] Loading PlantDoc 8-view cache from {PD_CACHE}...", flush=True)
        return torch.load(PD_CACHE, map_location="cpu", weights_only=False)

    print("[*] Building PlantDoc full 8-view cache (2,668 train x 8 + 252 test)...", flush=True)
    t0 = time.time()
    train_dir, test_dir = resolve_plantdoc_paths(ROOT / "plantdoc")
    assert train_dir is not None and test_dir is not None
    classes = sorted(
        set(d.name for d in train_dir.iterdir() if d.is_dir())
        & set(d.name for d in test_dir.iterdir() if d.is_dir())
    )

    models = load_backbones(device)
    bio_mean, bio_std = extract_norm_stats(models.bioclip_transforms)
    aug_bio = build_augmentation_pipeline(bio_mean, bio_std)
    aug_dino = build_augmentation_pipeline(models.dino_config["mean"], models.dino_config["std"])

    text_protos = build_text_prototypes(classes, PLANTDOC_TAXONOMIC_PROMPTS, models.bioclip_model, models.tokenizer, device=device).cpu()

    train_paths, train_labels = [], []
    for c_idx, cname in enumerate(classes):
        for p in sorted((train_dir / cname).glob("*.*")):
            train_paths.append(str(p))
            train_labels.append(c_idx)

    test_paths, test_labels = [], []
    for c_idx, cname in enumerate(classes):
        for p in sorted((test_dir / cname).glob("*.*")):
            test_paths.append(str(p))
            test_labels.append(c_idx)

    # Extract train 8 views per image in batches
    n_train = len(train_paths)
    tr_bio = torch.empty((n_train, N_VIEWS, 512), dtype=torch.float32)
    tr_dino = torch.empty((n_train, N_VIEWS, 384), dtype=torch.float32)

    with torch.no_grad():
        for start in range(0, n_train, 16):
            batch_paths = train_paths[start:start + 16]
            b_tensors, d_tensors = [], []
            for idx_offset, p in enumerate(batch_paths):
                img = Image.open(p).convert("RGB")
                torch.manual_seed(SEED + 10_000 + start + idx_offset)
                b_tensors.append(models.bioclip_transforms(img))
                d_tensors.append(models.dino_transforms(img))
                for _ in range(N_VIEWS - 1):
                    b_tensors.append(aug_bio(img))
                    d_tensors.append(aug_dino(img))
            b_in = torch.stack(b_tensors).to(device)
            d_in = torch.stack(d_tensors).to(device)
            with torch.autocast(device_type="cuda", dtype=torch.float16) if device.type == "cuda" else torch.no_grad():
                bf = F.normalize(models.bioclip_model.encode_image(b_in).float(), dim=-1).cpu()
                df = F.normalize(models.dino_model(d_in).float(), dim=-1).cpu()
            bs = len(batch_paths)
            tr_bio[start:start + bs] = bf.view(bs, N_VIEWS, 512)
            tr_dino[start:start + bs] = df.view(bs, N_VIEWS, 384)
            if (start // 16) % 25 == 0:
                print(f"    train {min(start + bs, n_train)}/{n_train} ({time.time() - t0:.1f}s)", flush=True)

        # Extract test canonical 1-view
        te_bio_list, te_dino_list = [], []
        for start in range(0, len(test_paths), 64):
            batch_paths = test_paths[start:start + 64]
            imgs = [Image.open(p).convert("RGB") for p in batch_paths]
            b_in = torch.stack([models.bioclip_transforms(im) for im in imgs]).to(device)
            d_in = torch.stack([models.dino_transforms(im) for im in imgs]).to(device)
            with torch.autocast(device_type="cuda", dtype=torch.float16) if device.type == "cuda" else torch.no_grad():
                te_bio_list.append(F.normalize(models.bioclip_model.encode_image(b_in).float(), dim=-1).cpu())
                te_dino_list.append(F.normalize(models.dino_model(d_in).float(), dim=-1).cpu())
        te_bio = torch.cat(te_bio_list, dim=0)
        te_dino = torch.cat(te_dino_list, dim=0)

    payload = {
        "classes": classes,
        "train_paths": train_paths,
        "train_labels": torch.tensor(train_labels, dtype=torch.long),
        "train_bio_8view": tr_bio,
        "train_dino_8view": tr_dino,
        "test_paths": test_paths,
        "test_labels": torch.tensor(test_labels, dtype=torch.long),
        "test_bio": te_bio,
        "test_dino": te_dino,
        "text_protos": text_protos,
    }
    torch.save(payload, PD_CACHE)
    print(f"[*] Saved PlantDoc cache to {PD_CACHE} in {time.time() - t0:.1f}s", flush=True)
    return payload


def run_plantvillage_suite(device: torch.device) -> Dict:
    print("\n" + "=" * 80 + "\n  PART 1: PLANTVILLAGE FULL EVALUATION (STATIC BLEND vs FISHER+LW)\n" + "=" * 80, flush=True)
    data = torch.load(PV_CACHE, map_location="cpu", weights_only=False)
    bio, dino = data["bio_feats"], data["dino_feats"]
    labels = data["labels"].numpy()
    paths = data["paths"]
    classes = data["novel_classes"]
    text_protos = data["bio_text_protos"]
    C = len(classes)
    healthy_idx = find_healthy_indices(classes)
    species_arr = np.array([species_of(c, "plantvillage") for c in classes])
    class_idx = [np.where(labels == c)[0].tolist() for c in range(C)]

    # 1A. 11-class 5-shot, 30 Monte Carlo episodes (single-view reference)
    ep11_records = []
    for ep in range(30):
        rng = random.Random(SEED + ep * 17)
        si, qi = [], []
        for c in range(C):
            sh = class_idx[c].copy()
            rng.shuffle(sh)
            si.extend(sh[:K_SHOT])
            qi.extend(sh[K_SHOT:])
        ep11_records.append(run_methods_on_split(
            s_bio=bio[si], s_dino=dino[si], s_y=torch.tensor(labels[si], dtype=torch.long),
            q_bio=bio[qi], q_dino=dino[qi], q_y=labels[qi],
            text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
            species_arr=species_arr, support_weight=3, max_anchors=20, conf_threshold=0.70,
            include_extras=True,
        ))
    pv_11_summary = summarize_episodes(ep11_records)
    pv_11_paired = {
        "blend_vs_fisher_ind": paired_comparison(ep11_records, "static_blend", "fisher_inductive", "acc"),
        "blend_vs_fisher_trans": paired_comparison(ep11_records, "static_blend", "fisher_transductive", "acc"),
        "blend_vs_fisher_ind_fnr": paired_comparison(ep11_records, "static_blend", "fisher_inductive", "fnr"),
        "blend_vs_fisher_trans_fnr": paired_comparison(ep11_records, "static_blend", "fisher_transductive", "fnr"),
    }
    print("[PV 11-class 30-ep] " + " | ".join(
        f"{m}: acc={pv_11_summary['summary'][m]['acc']['mean']:.2f}+/-{pv_11_summary['summary'][m]['acc']['std']:.2f}, "
        f"FNR={pv_11_summary['summary'][m]['fnr']['mean']:.2f}%"
        for m in ("static_blend", "fisher_inductive", "fisher_transductive")
    ), flush=True)

    # 1B. Canonical single run (seed=42, raw 5-shot and 8-view augmented)
    models = load_backbones(device)
    sup_samples, qry_samples, _, _ = load_plantvillage(ROOT / "plantvillage", k_shot=K_SHOT, seed=SEED)
    path_to_idx = {os.path.basename(p): i for i, p in enumerate(paths)}
    si_can = [path_to_idx[os.path.basename(p)] for p, _ in sup_samples]
    qi_can = [path_to_idx[os.path.basename(p)] for p, _ in qry_samples]
    s_bio_aug, s_dino_aug, s_y_aug = extract_support_features(sup_samples, models, device=device)
    s_bio_aug, s_dino_aug, s_y_aug = s_bio_aug.cpu(), s_dino_aug.cpu(), s_y_aug.cpu()

    canon_raw = run_methods_on_split(
        s_bio=bio[si_can], s_dino=dino[si_can], s_y=torch.tensor(labels[si_can], dtype=torch.long),
        q_bio=bio[qi_can], q_dino=dino[qi_can], q_y=labels[qi_can],
        text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
        species_arr=species_arr, support_weight=3, max_anchors=20, conf_threshold=0.70,
        include_extras=True,
    )
    canon_8view = run_methods_on_split(
        s_bio=s_bio_aug, s_dino=s_dino_aug, s_y=s_y_aug,
        q_bio=bio[qi_can], q_dino=dino[qi_can], q_y=labels[qi_can],
        text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
        species_arr=species_arr, support_weight=3, max_anchors=20, conf_threshold=0.70,
        include_extras=True,
    )
    cpu_timing_pv = benchmark_algebra_cpu_ms(
        s_bio_aug, s_dino_aug, s_y_aug, bio[qi_can], dino[qi_can], text_protos, C
    )
    print(f"[PV Canonical 8-view] static_blend={canon_8view['static_blend']['acc']:.2f}% | "
          f"fisher_ind={canon_8view['fisher_inductive']['acc']:.2f}% | "
          f"fisher_trans={canon_8view['fisher_transductive']['acc']:.2f}%", flush=True)

    # 1C. PlantVillage 5-way K-shot ladder (K in {1, 5, 10, 15}, 50 episodes)
    pv_5way = {}
    for K in (1, 5, 10, 15):
        rng = random.Random(SEED)
        recs = []
        for _ in range(50):
            sampled = rng.sample(range(C), 5)
            cmap = {orig: loc for loc, orig in enumerate(sampled)}
            si, qi, sy, qy = [], [], [], []
            for orig in sampled:
                sh = class_idx[orig].copy()
                rng.shuffle(sh)
                si.extend(sh[:K])
                qi.extend(sh[K:])
                sy.extend([cmap[orig]] * K)
                qy.extend([cmap[orig]] * (len(sh) - K))
            sub_classes = [classes[o] for o in sampled]
            sub_healthy = find_healthy_indices(sub_classes)
            sub_species = np.array([species_of(c, "plantvillage") for c in sub_classes])
            recs.append(run_methods_on_split(
                s_bio=bio[si], s_dino=dino[si], s_y=torch.tensor(sy, dtype=torch.long),
                q_bio=bio[qi], q_dino=dino[qi], q_y=np.array(qy),
                text_protos=text_protos[sampled], n_classes=5, healthy_idx=sub_healthy,
                species_arr=sub_species, support_weight=3, max_anchors=20, conf_threshold=0.70,
                include_extras=False,
            ))
        pv_5way[f"{K}shot"] = summarize_episodes(recs)
        s = pv_5way[f"{K}shot"]["summary"]
        print(f"[PV 5-way {K}-shot] static_blend={s['static_blend']['acc']['mean']:.2f}% | "
              f"fisher_ind={s['fisher_inductive']['acc']['mean']:.2f}% | "
              f"fisher_trans={s['fisher_transductive']['acc']['mean']:.2f}%", flush=True)

    # 1D. PlantVillage streaming / batch-size subset check (8 episodes x 600 queries)
    stream_recs = []
    for ep in range(8):
        rng = random.Random(SEED + ep * 17)
        si, qi = [], []
        for c in range(C):
            sh = class_idx[c].copy()
            rng.shuffle(sh)
            si.extend(sh[:K_SHOT])
            qi.extend(sh[K_SHOT:])
        sub = random.Random(SEED + ep * 17 + 7).sample(qi, min(600, len(qi)))
        stream_recs.append(run_methods_on_split(
            s_bio=bio[si], s_dino=dino[si], s_y=torch.tensor(labels[si], dtype=torch.long),
            q_bio=bio[sub], q_dino=dino[sub], q_y=labels[sub],
            text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
            species_arr=species_arr, support_weight=3, max_anchors=20, conf_threshold=0.70,
            include_extras=False,
        ))
    pv_stream = summarize_episodes(stream_recs)

    return {
        "11class_30ep_singleview": {**pv_11_summary, "paired": pv_11_paired},
        "canonical_single_run_raw5": canon_raw,
        "canonical_single_run_8view": canon_8view,
        "cpu_algebra_timing": cpu_timing_pv,
        "5way_ladder_50ep": pv_5way,
        "streaming_8ep_600q": pv_stream,
    }


def run_plantdoc_suite(pd_cache: Dict) -> Dict:
    print("\n" + "=" * 80 + "\n  PART 2: PLANTDOC 27-WAY (50 EPISODES) & 5-WAY (50 EPISODES)\n" + "=" * 80, flush=True)
    classes = pd_cache["classes"]
    C = len(classes)
    tr_y = pd_cache["train_labels"].numpy()
    tr_bio8 = pd_cache["train_bio_8view"]
    tr_dino8 = pd_cache["train_dino_8view"]
    te_y = pd_cache["test_labels"].numpy()
    te_bio = pd_cache["test_bio"]
    te_dino = pd_cache["test_dino"]
    text_protos = pd_cache["text_protos"]

    healthy_idx = [i for i, c in enumerate(classes) if c in PD_HEALTHY_NAMES]
    species_arr = np.array([species_of(c, "plantdoc") for c in classes])
    tr_idx_by_c = [np.where(tr_y == c)[0].tolist() for c in range(C)]
    te_idx_by_c = [np.where(te_y == c)[0].tolist() for c in range(C)]

    # 2A. 27-way 5-shot stress test: 50 Monte Carlo episodes (resampling 135 support leaves per episode)
    ep27_w1, ep27_w2 = [], []
    for ep in range(50):
        rng = random.Random(SEED + ep * 17)
        si = []
        for c in range(C):
            sh = tr_idx_by_c[c].copy()
            rng.shuffle(sh)
            si.extend(sh[:K_SHOT])
        si_np = np.array(si)
        s_bio = tr_bio8[si_np].reshape(-1, 512)
        s_dino = tr_dino8[si_np].reshape(-1, 384)
        s_y = torch.repeat_interleave(torch.tensor(tr_y[si_np], dtype=torch.long), N_VIEWS)

        rec_w1 = run_methods_on_split(
            s_bio=s_bio, s_dino=s_dino, s_y=s_y,
            q_bio=te_bio, q_dino=te_dino, q_y=te_y,
            text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
            species_arr=species_arr, support_weight=1, max_anchors=2, conf_threshold=None,
            include_extras=True,
        )
        ep27_w1.append(rec_w1)

        # Also record transductive with support_weight=2 for sensitivity completeness
        rec_w2 = run_methods_on_split(
            s_bio=s_bio, s_dino=s_dino, s_y=s_y,
            q_bio=te_bio, q_dino=te_dino, q_y=te_y,
            text_protos=text_protos, n_classes=C, healthy_idx=healthy_idx,
            species_arr=species_arr, support_weight=2, max_anchors=2, conf_threshold=None,
            include_extras=False,
        )
        ep27_w2.append(rec_w2)
        if (ep + 1) % 10 == 0:
            print(f"    [PD 27-way] completed {ep + 1}/50 episodes", flush=True)

    pd_27_summary = summarize_episodes(ep27_w1)
    pd_27_w2_summary = summarize_episodes(ep27_w2)
    pd_27_paired = {
        "blend_vs_fisher_ind": paired_comparison(ep27_w1, "static_blend", "fisher_inductive", "acc"),
        "blend_vs_fisher_trans_w1": paired_comparison(ep27_w1, "static_blend", "fisher_transductive", "acc"),
        "blend_vs_fisher_trans_w2": paired_comparison(ep27_w2, "static_blend", "fisher_transductive", "acc"),
        "fisher_ind_vs_trans_w1": paired_comparison(ep27_w1, "fisher_inductive", "fisher_transductive", "acc"),
        "blend_vs_fisher_trans_w1_fnr": paired_comparison(ep27_w1, "static_blend", "fisher_transductive", "fnr"),
        "blend_vs_fisher_trans_w1_f1": paired_comparison(ep27_w1, "static_blend", "fisher_transductive", "f1"),
    }
    s27 = pd_27_summary["summary"]
    print("[PD 27-way 50-ep (w_sup=1)] " + " | ".join(
        f"{m}: {s27[m]['acc']['mean']:.2f}+/-{s27[m]['acc']['std']:.2f} (F1 {s27[m]['f1']['mean']:.2f}, FNR {s27[m]['fnr']['mean']:.2f}%)"
        for m in ("static_blend", "fisher_inductive", "fisher_transductive", "cascaded_edge")
    ), flush=True)
    print(f"    [PD 27-way w_sup=2 transductive]: {pd_27_w2_summary['summary']['fisher_transductive']['acc']['mean']:.2f}+/-"
          f"{pd_27_w2_summary['summary']['fisher_transductive']['acc']['std']:.2f}", flush=True)

    # CPU algebra timing on 27-way
    s0 = ep27_w1[0]  # dummy check, run timing on episode 0 tensors
    rng0 = random.Random(SEED)
    si0 = []
    for c in range(C):
        sh = tr_idx_by_c[c].copy()
        rng0.shuffle(sh)
        si0.extend(sh[:K_SHOT])
    si0_np = np.array(si0)
    cpu_timing_pd = benchmark_algebra_cpu_ms(
        tr_bio8[si0_np].reshape(-1, 512),
        tr_dino8[si0_np].reshape(-1, 384),
        torch.repeat_interleave(torch.tensor(tr_y[si0_np], dtype=torch.long), N_VIEWS),
        te_bio, te_dino, text_protos, C,
    )

    # 2B. PlantDoc 5-way 5-shot (50 episodes)
    # Protocol (i): fixed seed-42 support pool (matching benchmark_engine.run_plantdoc_episodic)
    rng_pool = random.Random(SEED)
    si_fixed = []
    for c in range(C):
        sh = tr_idx_by_c[c].copy()
        rng_pool.shuffle(sh)
        si_fixed.extend(sh[:K_SHOT])
    si_fixed_np = np.array(si_fixed)

    rng5_fixed = random.Random(SEED)
    rng5_fresh = random.Random(SEED)
    ep5_fixed, ep5_fresh = [], []
    for ep in range(50):
        sampled = rng5_fixed.sample(range(C), 5)
        cmap = {orig: loc for loc, orig in enumerate(sampled)}
        sub_classes = [classes[o] for o in sampled]
        sub_healthy = [i for i, c in enumerate(sub_classes) if c in PD_HEALTHY_NAMES]
        sub_species = np.array([species_of(c, "plantdoc") for c in sub_classes])

        # Queries from test split for sampled classes
        qi = np.concatenate([te_idx_by_c[o] for o in sampled])
        qy = np.array([cmap[v] for v in te_y[qi]], dtype=np.int64)

        # (i) fixed support pool (seed=42)
        mask_fixed = np.isin(tr_y[si_fixed_np], sampled)
        idx_fixed = si_fixed_np[mask_fixed]
        sy_fixed = torch.repeat_interleave(
            torch.tensor([cmap[int(v)] for v in tr_y[idx_fixed]], dtype=torch.long), N_VIEWS
        )
        ep5_fixed.append(run_methods_on_split(
            s_bio=tr_bio8[idx_fixed].reshape(-1, 512),
            s_dino=tr_dino8[idx_fixed].reshape(-1, 384),
            s_y=sy_fixed,
            q_bio=te_bio[qi], q_dino=te_dino[qi], q_y=qy,
            text_protos=text_protos[sampled], n_classes=5, healthy_idx=sub_healthy,
            species_arr=sub_species, support_weight=2, max_anchors=2, conf_threshold=None,
            include_extras=False,
        ))

        # (ii) fresh support draw per episode
        si_ep, sy_ep = [], []
        for o in sampled:
            sh = tr_idx_by_c[o].copy()
            rng5_fresh.shuffle(sh)
            si_ep.extend(sh[:K_SHOT])
            sy_ep.extend([cmap[o]] * K_SHOT)
        si_ep_np = np.array(si_ep)
        ep5_fresh.append(run_methods_on_split(
            s_bio=tr_bio8[si_ep_np].reshape(-1, 512),
            s_dino=tr_dino8[si_ep_np].reshape(-1, 384),
            s_y=torch.repeat_interleave(torch.tensor(sy_ep, dtype=torch.long), N_VIEWS),
            q_bio=te_bio[qi], q_dino=te_dino[qi], q_y=qy,
            text_protos=text_protos[sampled], n_classes=5, healthy_idx=sub_healthy,
            species_arr=sub_species, support_weight=2, max_anchors=2, conf_threshold=None,
            include_extras=False,
        ))

    pd_5_fixed_sum = summarize_episodes(ep5_fixed)
    pd_5_fresh_sum = summarize_episodes(ep5_fresh)
    pd_5_paired_fixed = {
        "blend_vs_fisher_ind": paired_comparison(ep5_fixed, "static_blend", "fisher_inductive", "acc"),
        "blend_vs_fisher_trans": paired_comparison(ep5_fixed, "static_blend", "fisher_transductive", "acc"),
    }
    pd_5_paired_fresh = {
        "blend_vs_fisher_ind": paired_comparison(ep5_fresh, "static_blend", "fisher_inductive", "acc"),
        "blend_vs_fisher_trans": paired_comparison(ep5_fresh, "static_blend", "fisher_transductive", "acc"),
    }
    sf = pd_5_fixed_sum["summary"]
    sfr = pd_5_fresh_sum["summary"]
    print(f"[PD 5-way 50-ep (fixed pool)] static_blend={sf['static_blend']['acc']['mean']:.2f}% | "
          f"fisher_ind={sf['fisher_inductive']['acc']['mean']:.2f}% | "
          f"fisher_trans={sf['fisher_transductive']['acc']['mean']:.2f}%", flush=True)
    print(f"[PD 5-way 50-ep (fresh draw)] static_blend={sfr['static_blend']['acc']['mean']:.2f}% | "
          f"fisher_ind={sfr['fisher_inductive']['acc']['mean']:.2f}% | "
          f"fisher_trans={sfr['fisher_transductive']['acc']['mean']:.2f}%", flush=True)

    return {
        "27way_50ep_wsup1": {
            **pd_27_summary,
            "per_episode": ep27_w1,
            "paired": pd_27_paired,
        },
        "27way_50ep_wsup2": {
            **pd_27_w2_summary,
            "per_episode": ep27_w2,
        },
        "cpu_algebra_timing": cpu_timing_pd,
        "5way_50ep_fixed_support_pool": {
            **pd_5_fixed_sum,
            "paired": pd_5_paired_fixed,
        },
        "5way_50ep_fresh_support_draw": {
            **pd_5_fresh_sum,
            "paired": pd_5_paired_fresh,
        },
    }


def fmt_ms(d: Optional[Dict]) -> str:
    if d is None:
        return "—"
    return f"{d['mean']:.2f} ± {d['std']:.2f}"


def write_markdown_report(results: Dict, out_md: Path) -> None:
    pv = results["plantvillage"]
    pd = results["plantdoc"]

    lines = [
        "# Static Blend vs. BioDINO-Edge (Fisher + Ledoit-Wolf) & 50-Episode PlantDoc 27-Way Stress Test",
        "",
        f"Generated: `{results['date']}` | Seed base: `{SEED}` | Scale: `{SCALE}` | `w_base={W_BASE}` | `w_lda={W_LDA}`",
        "",
        "## 1. PlantVillage (11-Class Controlled Benchmark, 30 Monte Carlo Episodes, Single-View Reference)",
        "",
        "| Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    s11 = pv["11class_30ep_singleview"]["summary"]
    for label, key in [
        ("Top-1 Accuracy (%)", "acc"),
        ("Macro F1-Score (%)", "f1"),
        ("Clinical FNR (%)", "fnr"),
        ("Cross-Species Confusion (%)", "cross_species"),
        ("ECE (%)", "ece"),
        ("MCE (%)", "mce"),
        ("AURC (max-prob, %)", "aurc_maxp"),
        ("AURC (Shannon C(x), %)", "aurc_shannon"),
    ]:
        lines.append(
            f"| {label} | {fmt_ms(s11['static_blend'][key])} | "
            f"{fmt_ms(s11['fisher_inductive'][key])} | {fmt_ms(s11['fisher_transductive'][key])} |"
        )
    lines.append(
        f"| Peak Episode Accuracy (%) | {s11['static_blend']['acc']['max']:.2f} | "
        f"{s11['fisher_inductive']['acc']['max']:.2f} | {s11['fisher_transductive']['acc']['max']:.2f} |"
    )

    p11 = pv["11class_30ep_singleview"]["paired"]
    lines += [
        "",
        f"- **Paired PV 11-class (Fisher Ind vs Static Blend):** Δ = {p11['blend_vs_fisher_ind']['mean_diff_pp']:+.2f} pp, "
        f"p = {p11['blend_vs_fisher_ind']['paired_p']:.2e}, W/L/T = {p11['blend_vs_fisher_ind']['wins_b']}/"
        f"{p11['blend_vs_fisher_ind']['losses_b']}/{p11['blend_vs_fisher_ind']['ties']}",
        f"- **Paired PV 11-class (Fisher Trans vs Static Blend):** Δ = {p11['blend_vs_fisher_trans']['mean_diff_pp']:+.2f} pp, "
        f"p = {p11['blend_vs_fisher_trans']['paired_p']:.2e}, W/L/T = {p11['blend_vs_fisher_trans']['wins_b']}/"
        f"{p11['blend_vs_fisher_trans']['losses_b']}/{p11['blend_vs_fisher_trans']['ties']}",
        "",
        "## 2. PlantVillage Canonical Single Run (Seed 42, 9,330 Queries)",
        "",
        "| Setup / Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for label, blk in [("Raw 5-shot", pv["canonical_single_run_raw5"]), ("8-view aug (N=440)", pv["canonical_single_run_8view"])]:
        lines.append(
            f"| {label}: Acc / F1 (%) | {blk['static_blend']['acc']:.2f} / {blk['static_blend']['f1']:.2f} | "
            f"{blk['fisher_inductive']['acc']:.2f} / {blk['fisher_inductive']['f1']:.2f} | "
            f"{blk['fisher_transductive']['acc']:.2f} / {blk['fisher_transductive']['f1']:.2f} |"
        )
        lines.append(
            f"| {label}: FNR / Cross-Species (%) | {blk['static_blend']['fnr']:.2f} / {blk['static_blend']['cross_species']:.3f} | "
            f"{blk['fisher_inductive']['fnr']:.2f} / {blk['fisher_inductive']['cross_species']:.3f} | "
            f"{blk['fisher_transductive']['fnr']:.2f} / {blk['fisher_transductive']['cross_species']:.3f} |"
        )

    lines += [
        "",
        "## 3. PlantVillage 5-Way K-Shot Ladder (50 Episodes Each)",
        "",
        "| Shot | Static Blend Acc / FNR (%) | Fisher + LW Ind Acc / FNR (%) | Fisher + LW Trans Acc / FNR (%) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for K in (1, 5, 10, 15):
        sk = pv["5way_ladder_50ep"][f"{K}shot"]["summary"]
        lines.append(
            f"| {K}-shot | {fmt_ms(sk['static_blend']['acc'])} / {fmt_ms(sk['static_blend']['fnr'])} | "
            f"{fmt_ms(sk['fisher_inductive']['acc'])} / {fmt_ms(sk['fisher_inductive']['fnr'])} | "
            f"{fmt_ms(sk['fisher_transductive']['acc'])} / {fmt_ms(sk['fisher_transductive']['fnr'])} |"
        )

    lines += [
        "",
        "## 4. PlantDoc 27-Way 5-Shot Stress Test — 50 Monte Carlo Episodes (135 Support Resampled/Ep, 252 Test Queries, 8-View)",
        "",
        "| Metric | Static Blend | Fisher + LW (Inductive) | Fisher + LW (Transductive, w=1) | Fisher + LW (Transductive, w=2) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    s27 = pd["27way_50ep_wsup1"]["summary"]
    s27_w2 = pd["27way_50ep_wsup2"]["summary"]
    for label, key in [
        ("Top-1 Accuracy (%)", "acc"),
        ("Macro F1-Score (%)", "f1"),
        ("Clinical FNR (%)", "fnr"),
        ("Cross-Species Confusion (%)", "cross_species"),
        ("ECE (%)", "ece"),
        ("MCE (%)", "mce"),
        ("AURC (max-prob, %)", "aurc_maxp"),
        ("AURC (Shannon C(x), %)", "aurc_shannon"),
    ]:
        lines.append(
            f"| {label} | {fmt_ms(s27['static_blend'][key])} | {fmt_ms(s27['fisher_inductive'][key])} | "
            f"{fmt_ms(s27['fisher_transductive'][key])} | {fmt_ms(s27_w2['fisher_transductive'][key])} |"
        )
    lines.append(
        f"| Min – Max Accuracy (%) | {s27['static_blend']['acc']['min']:.2f} – {s27['static_blend']['acc']['max']:.2f} | "
        f"{s27['fisher_inductive']['acc']['min']:.2f} – {s27['fisher_inductive']['acc']['max']:.2f} | "
        f"{s27['fisher_transductive']['acc']['min']:.2f} – {s27['fisher_transductive']['acc']['max']:.2f} | "
        f"{s27_w2['fisher_transductive']['acc']['min']:.2f} – {s27_w2['fisher_transductive']['acc']['max']:.2f} |"
    )

    p27 = pd["27way_50ep_wsup1"]["paired"]
    lines += [
        "",
        f"- **Paired PD 27-way (Fisher Ind vs Static Blend):** Δ = {p27['blend_vs_fisher_ind']['mean_diff_pp']:+.2f} pp, "
        f"p = {p27['blend_vs_fisher_ind']['paired_p']:.2e}, W/L/T = {p27['blend_vs_fisher_ind']['wins_b']}/"
        f"{p27['blend_vs_fisher_ind']['losses_b']}/{p27['blend_vs_fisher_ind']['ties']}",
        f"- **Paired PD 27-way (Fisher Trans w=1 vs Static Blend):** Δ = {p27['blend_vs_fisher_trans_w1']['mean_diff_pp']:+.2f} pp, "
        f"p = {p27['blend_vs_fisher_trans_w1']['paired_p']:.2e}, W/L/T = {p27['blend_vs_fisher_trans_w1']['wins_b']}/"
        f"{p27['blend_vs_fisher_trans_w1']['losses_b']}/{p27['blend_vs_fisher_trans_w1']['ties']}",
        f"- **Paired PD 27-way (Fisher Trans w=1 vs Fisher Ind):** Δ = {p27['fisher_ind_vs_trans_w1']['mean_diff_pp']:+.2f} pp, "
        f"p = {p27['fisher_ind_vs_trans_w1']['paired_p']:.2e}, W/L/T = {p27['fisher_ind_vs_trans_w1']['wins_b']}/"
        f"{p27['fisher_ind_vs_trans_w1']['losses_b']}/{p27['fisher_ind_vs_trans_w1']['ties']}",
        "",
        "## 5. PlantDoc 5-Way 5-Shot (50 Episodes, 8-View)",
        "",
        "| Protocol | Static Blend Acc / F1 (%) | Fisher + LW Ind Acc / F1 (%) | Fisher + LW Trans Acc / F1 (%) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for label, blk in [
        ("Fixed seed-42 support pool", pd["5way_50ep_fixed_support_pool"]["summary"]),
        ("Fresh support draw per episode", pd["5way_50ep_fresh_support_draw"]["summary"]),
    ]:
        lines.append(
            f"| {label} | {fmt_ms(blk['static_blend']['acc'])} / {fmt_ms(blk['static_blend']['f1'])} | "
            f"{fmt_ms(blk['fisher_inductive']['acc'])} / {fmt_ms(blk['fisher_inductive']['f1'])} | "
            f"{fmt_ms(blk['fisher_transductive']['acc'])} / {fmt_ms(blk['fisher_transductive']['f1'])} |"
        )

    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    t_all = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Device: {device}", flush=True)

    pv_res = run_plantvillage_suite(device)
    pd_cache = load_or_build_plantdoc_cache(device)
    pd_res = run_plantdoc_suite(pd_cache)

    payload = {
        "date": "2026-11-29",
        "protocol": {
            "seed": SEED,
            "k_shot": K_SHOT,
            "scale": SCALE,
            "w_text": W_TEXT,
            "w_base": W_BASE,
            "w_lda": W_LDA,
            "tau": TAU,
            "n_views_plantdoc": N_VIEWS,
        },
        "plantvillage": pv_res,
        "plantdoc": pd_res,
        "runtime_seconds": round(time.time() - t_all, 1),
    }

    out_json = OUT_DIR / "static_blend_vs_fisher_and_plantdoc50ep_2026-11-29.json"
    out_md = OUT_DIR / "static_blend_vs_fisher_summary_2026-11-29.md"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown_report(payload, out_md)
    print(f"\n[OK] Saved JSON: {out_json}")
    print(f"[OK] Saved MD:   {out_md}")
    print(f"[OK] Total time: {time.time() - t_all:.1f}s")


if __name__ == "__main__":
    main()
