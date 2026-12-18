# -*- coding: utf-8 -*-
r"""
Prepare a stratified PlantVillage held-out test bundle (10 or 20 images/class)
from the 50% calibration-disjoint query pool for Galaxy S24 FE benchmarking.

Usage:
    .\.venv\Scripts\python.exe experiments\edge_device_benchmark\prepare_stratified_handset_bundle.py --per-class 10
"""

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT), str(ROOT / "pipeline")):
    if p not in sys.path:
        sys.path.insert(0, p)

from pipeline.core_math import (  # noqa: E402
    S_CAL_DEFAULT,
    apply_healthy_cost,
    calculate_shannon_confidence,
    fit_mahalanobis,
    score_mahalanobis,
)
from pipeline.data_engine import find_healthy_indices, load_plantvillage  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-class", type=int, default=10, help="Images per class (10 -> 110, 20 -> 220)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "stratified_bundle",
    )
    ap.add_argument(
        "--sync-to-android",
        action="store_true",
        help="Replace android_app/app/src/benchmark/assets/images/ with the generated bundle.",
    )
    args = ap.parse_args()

    sup, qry, classes, _ = load_plantvillage(ROOT / "plantvillage", k_shot=5, seed=42)
    n_classes = len(classes)
    healthy = find_healthy_indices(classes)

    # Canonical 50/50 calibration/held-out split on episode-0 queries (seed=42)
    q_y = np.array([y for _, y in qry], dtype=np.int64)
    rng_split = np.random.RandomState(42)
    cal_mask = np.zeros(len(qry), dtype=bool)
    for c in range(n_classes):
        idx = np.where(q_y == c)[0]
        rng_split.shuffle(idx)
        cal_mask[idx[: len(idx) // 2]] = True
    heldout_idx = np.where(~cal_mask)[0]

    # Fit INT8 Calibrated Mahalanobis on cached seed-42 8-view INT8 support features
    int8_npz = ROOT / "experiments/quantization_accuracy/results/onnx_feature_cache/plantvillage_seed42_int8.npz"
    npz = np.load(int8_npz)
    sd = npz["sd"].reshape(-1, npz["sd"].shape[-1])
    sy = np.repeat(npz["s_y"], 8) if len(npz["s_y"]) * 8 == len(sd) else npz["s_y"].reshape(-1)
    priors = np.full(n_classes, 1.0 / n_classes, dtype=np.float64)
    md_int8 = fit_mahalanobis(sd, sy, n_classes, covariance="full", priors=priors)

    # Also load pre-extracted DINOv2 features by path to score held-out candidates
    pv_cache = torch.load(ROOT / "cache_artifacts/pv_novel_embeddings.pt", map_location="cpu", weights_only=False)
    path_to_idx = {str(Path(p)): i for i, p in enumerate(pv_cache["paths"])}
    dino_feats = pv_cache["dino_feats"].numpy()

    rng_sample = np.random.RandomState(args.seed)
    img_out = args.out_dir / "images"
    if img_out.exists():
        shutil.rmtree(img_out)
    img_out.mkdir(parents=True, exist_ok=True)

    manifest = []
    fast_exits = 0
    counter = 0
    for c in range(n_classes):
        c_held = [i for i in heldout_idx if q_y[i] == c]
        rng_sample.shuffle(c_held)
        chosen = c_held[: args.per_class]
        for qi in chosen:
            src_path = Path(qry[qi][0])
            dst_name = f"pv_{counter:03d}_{classes[c].lower().replace('(', '').replace(')', '')[:24]}{src_path.suffix.lower()}"
            shutil.copy2(src_path, img_out / dst_name)

            feat = dino_feats[path_to_idx[str(src_path)]][None, :]
            logits = score_mahalanobis(md_int8, feat, S_CAL_DEFAULT)
            probs = F.softmax(torch.from_numpy(logits).float(), dim=-1).numpy()
            adj = apply_healthy_cost(probs, healthy, beta_h=0.70)
            conf = float(calculate_shannon_confidence(torch.from_numpy(adj).float(), n_classes).item())
            pred = int(adj.argmax(axis=-1)[0])
            is_fast = (conf >= 0.90) and (pred not in healthy)
            fast_exits += int(is_fast)
            manifest.append(
                dict(
                    asset=dst_name,
                    class_idx=c,
                    class_name=classes[c],
                    is_healthy=(c in healthy),
                    tier1_pred=pred,
                    tier1_conf=round(conf, 4),
                    expected_fast_exit=bool(is_fast),
                    source_rel=str(src_path.relative_to(ROOT)),
                )
            )
            counter += 1

    meta = dict(
        total_images=len(manifest),
        per_class=args.per_class,
        calibration_pool_size=int(cal_mask.sum()),
        heldout_pool_size=int((~cal_mask).sum()),
        expected_python_tier1_fast_exit_pct=round(100.0 * fast_exits / len(manifest), 2),
        images=manifest,
    )
    (args.out_dir / "manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Prepared {len(manifest)} stratified held-out images in {img_out}")
    print(f"Expected Tier-1 Calibrated Mahalanobis fast-exit rate (Python features, tau=0.90, beta_h=0.70, nohf=True): {meta['expected_python_tier1_fast_exit_pct']}% ({fast_exits}/{len(manifest)})")

    if args.sync_to_android:
        android_imgs = ROOT / "android_app/app/src/benchmark/assets/images"
        shutil.rmtree(android_imgs)
        shutil.copytree(img_out, android_imgs)
        print(f"Synced {len(manifest)} images -> {android_imgs}")


if __name__ == "__main__":
    main()
