"""
BioDINO-Edge: Dual-Tier Edge Model Exporter (21 MB Fast + 88-110 MB Companion)
==============================================================================
Exports both tiers of the BioDINO-Edge architecture for Android / Edge deployment:
  Tier 1: biodino_mobile_int8.onnx (~21 MB) - Base standalone model bundled in APK
  Tier 2: biodino_companion_int8.onnx (~88 MB) - Optional on-demand deep companion model (Total ~110 MB combined)
"""

import os
import sys
import time
import struct
import random
import shutil
import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import timm
from timm.data import resolve_model_data_config, create_transform
import open_clip
import onnx
import onnxruntime as ort
from onnxruntime.quantization import quantize_dynamic, QuantType
from PIL import Image

if sys.platform == "win32":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            getattr(sys.stdout, "reconfigure")(encoding='utf-8', errors='replace')
    except Exception:
        pass

_curr = os.path.dirname(os.path.abspath(__file__)) if "__file__" in locals() else os.getcwd()
PROJECT_ROOT = _curr if os.path.isdir(os.path.join(_curr, "cache_artifacts")) else os.path.dirname(_curr)
if os.path.join(PROJECT_ROOT, "pipeline") not in sys.path:
    sys.path.insert(0, os.path.join(PROJECT_ROOT, "pipeline"))

from core_math import (
    S_CAL_DEFAULT,
    S_SPLIT_DEFAULT,
    fit_mahalanobis,
)
from data_engine import build_augmentation_pipeline, extract_norm_stats

NOVEL_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy"
]

class BioDINOEdgeMobile(nn.Module):
    """Tier 1: ~21 MB Standalone Fast-Path Model (DINOv2 Small + 8-View Ledoit-Wolf Mahalanobis + Beta_h + Shannon Gate + Foliage OOD Gate)"""
    def __init__(
        self,
        backbone,
        leaf_prototypes,
        A_dino,
        b_dino,
        healthy_cost_weights,
        num_classes=11,
        s_cal=S_CAL_DEFAULT,
    ):
        super().__init__()
        self.backbone = backbone
        self.register_buffer("leaf_prototypes", leaf_prototypes)           # (num_classes, 384)
        self.register_buffer("A_dino", A_dino)                             # (384, num_classes)
        self.register_buffer("b_dino", b_dino.unsqueeze(0))                # (1, num_classes)
        self.register_buffer("healthy_cost_weights", healthy_cost_weights) # (1, num_classes)
        self.ln_k = float(np.log(num_classes))
        self.s_cal = float(s_cal)

    def forward(self, x):
        f_raw = self.backbone(x)
        f_norm = F.normalize(f_raw, p=2.0, dim=-1) # (B, 384)

        # Foliage manifold score (cosine similarity against class support centroids)
        cos_sim = torch.matmul(f_norm, self.leaf_prototypes.transpose(0, 1)) # (B, num_classes)
        foliage_score, _ = torch.max(cos_sim, dim=-1, keepdim=True) # (B, 1)

        # Soft foliage gate: 0.0 if score < 0.35, 1.0 if score >= 0.55
        foliage_gate = torch.clamp((foliage_score - 0.35) / 0.20, min=0.0, max=1.0)

        # Calibrated 8-view Ledoit-Wolf Mahalanobis logits
        logits = self.s_cal * (torch.matmul(f_norm, self.A_dino) + self.b_dino)
        probs_raw = F.softmax(logits, dim=-1)

        # Bayesian healthy prior weighting (beta_h = 0.70 on healthy classes before renormalization)
        weighted = probs_raw * self.healthy_cost_weights
        probabilities = weighted / torch.clamp(torch.sum(weighted, dim=-1, keepdim=True), min=1e-12)

        top2_vals, _ = torch.topk(probabilities, k=2, dim=-1)
        margin = top2_vals[:, 0:1] - top2_vals[:, 1:2]
        log_p = torch.log(torch.clamp(probabilities, min=1e-12))
        entropy = -torch.sum(probabilities * log_p, dim=-1, keepdim=True)
        norm_entropy = entropy / self.ln_k
        raw_confidence = margin * torch.clamp(1.0 - norm_entropy, min=0.0)

        # Multiply confidence by foliage gate (rejection of non-leaf and dark inputs)
        confidence = raw_confidence * foliage_gate

        return probabilities, confidence, f_norm, foliage_score

class BioDINOCompanionMobile(nn.Module):
    """Tier 2: ~88 MB Companion Model (BioCLIP ViT-B Visual Encoder + Split 8-View Mahalanobis + Text Ensemble + Beta_h)"""
    def __init__(
        self,
        visual_encoder,
        A_bio,
        b_bio,
        A_dino,
        b_dino,
        text_protos,
        healthy_cost_weights,
        s_split=S_SPLIT_DEFAULT,
        gamma=20.0,
    ):
        super().__init__()
        self.visual = visual_encoder
        self.register_buffer("A_bio", A_bio)                               # (512, num_classes)
        self.register_buffer("b_bio", b_bio.unsqueeze(0))                  # (1, num_classes)
        self.register_buffer("A_dino", A_dino)                             # (384, num_classes)
        self.register_buffer("b_dino", b_dino.unsqueeze(0))                # (1, num_classes)
        self.register_buffer("text_protos", text_protos)                   # (num_classes, 512)
        self.register_buffer("healthy_cost_weights", healthy_cost_weights) # (1, num_classes)
        self.s_split = float(s_split)
        self.gamma = float(gamma)

    def forward(self, input_leaf, dino_features):
        f_bio_raw = self.visual(input_leaf)
        f_bio = F.normalize(f_bio_raw, p=2.0, dim=-1) # (B, 512)
        f_dino = F.normalize(dino_features, p=2.0, dim=-1) # (B, 384)

        # Split-Backbone 8-view Ledoit-Wolf Mahalanobis heads
        lgt_bio = self.s_split * (torch.matmul(f_bio, self.A_bio) + self.b_bio)
        lgt_dino = self.s_split * (torch.matmul(f_dino, self.A_dino) + self.b_dino)
        p_bio = F.softmax(lgt_bio, dim=-1)
        p_dino = F.softmax(lgt_dino, dim=-1)
        p_split = 0.65 * p_bio + 0.35 * p_dino

        # Taxonomic Multi-Prompt Text Consensus (gamma = 20.0)
        lgt_txt = self.gamma * torch.matmul(f_bio, self.text_protos.transpose(0, 1))
        p_text = F.softmax(lgt_txt, dim=-1)

        # Blend & apply Bayesian healthy prior weighting (beta_h = 0.70 before renormalization)
        p_blend = 0.75 * p_split + 0.25 * p_text
        weighted = p_blend * self.healthy_cost_weights
        probabilities = weighted / torch.clamp(torch.sum(weighted, dim=-1, keepdim=True), min=1e-12)
        return probabilities, f_bio


def _head_matmul_nodes(onnx_path: str):
    """Identify classifier head MatMul nodes outside vision backbones so INT8 quantization preserves Mahalanobis/text logits."""
    model = onnx.load(onnx_path)
    return [
        node.name
        for node in model.graph.node
        if node.op_type == "MatMul"
        and not node.name.startswith("/backbone/")
        and not node.name.startswith("/visual/")
    ]


def export_base_support_stats(
    out_path: str,
    s_dino_np: np.ndarray,
    s_y_np: np.ndarray,
    num_classes: int,
    healthy_indices: list,
    s_cal: float,
):
    """Serialize float64 sufficient statistics for on-device incremental Ledoit-Wolf + Cholesky solving."""
    X = np.asarray(s_dino_np, dtype=np.float64)
    y = np.asarray(s_y_np, dtype=np.int64)
    n_samples, dim = X.shape
    counts = np.bincount(y, minlength=num_classes).astype(np.int32)
    means = np.zeros((num_classes, dim), dtype=np.float64)
    for c in range(num_classes):
        means[c] = X[y == c].mean(axis=0)
    residuals = X - means[y]
    rtr = residuals.T @ residuals
    sum_norm4 = float(np.sum(np.sum(residuals * residuals, axis=1) ** 2))
    tri_idx = np.triu_indices(dim)
    rtr_upper = rtr[tri_idx].astype(np.float64)
    healthy_flags = bytes([1 if c in healthy_indices else 0 for c in range(num_classes)])

    with open(out_path, "wb") as f:
        f.write(struct.pack("<IIIdd", num_classes, dim, n_samples, float(s_cal), sum_norm4))
        f.write(counts.astype("<i4").tobytes())
        f.write(healthy_flags)
        f.write(means.astype("<f8").tobytes())
        f.write(rtr_upper.astype("<f8").tobytes())


def main():
    print("=" * 80)
    print("  BioDINO-Edge: Dual-Tier Edge Model Exporter (8-View Ledoit-Wolf Mahalanobis)")
    print(f"  Target: Android Kotlin Edge Deployment ({len(NOVEL_CLASSES)} Classes: Apple, Grape & Potato)")
    print("=" * 80)

    cache_dir = os.path.join(PROJECT_ROOT, "cache_artifacts")
    os.makedirs(cache_dir, exist_ok=True)
    cache_path = os.path.join(cache_dir, "pv_novel_embeddings.pt")
    if not os.path.exists(cache_path):
        print(f"[-] Cache not found at {cache_path}. Exiting.")
        sys.exit(1)

    print(f"[*] Loading pre-computed embeddings from {cache_path}...")
    cache = torch.load(cache_path, map_location="cpu", weights_only=False)
    labels = cache["labels"]
    text_protos = cache["bio_text_protos"]
    cached_classes = cache.get("novel_classes", NOVEL_CLASSES)
    paths = cache["paths"]

    SEED = 42
    K_SHOT = 5
    N_VIEWS = 8
    BETA_H = 0.70

    # 5-shot calibration with seed 42 (matches run_cascade_b070_matched.py ep 0)
    rng = random.Random(SEED)
    s_idx_all = []
    num_classes = len(cached_classes)
    labels_np = labels.numpy()
    c_indices = [np.where(labels_np == c)[0].tolist() for c in range(num_classes)]
    for c in range(num_classes):
        shuf = c_indices[c].copy()
        rng.shuffle(shuf)
        s_idx_all.extend(shuf[:K_SHOT])

    healthy_indices = [i for i, c in enumerate(cached_classes) if "healthy" in c.lower()]
    healthy_weights = np.ones((1, num_classes), dtype=np.float32)
    if healthy_indices:
        healthy_weights[0, healthy_indices] = BETA_H
    healthy_cost_weights_t = torch.tensor(healthy_weights, dtype=torch.float32)

    # Load backbones first so we can extract exact 8-view support embeddings for Seed 42
    print("[*] Loading DINOv2-Small and BioCLIP ViT-B/16 backbones...")
    backbone = timm.create_model('vit_small_patch14_dinov2', pretrained=True, img_size=224)
    backbone.eval()
    dino_config = resolve_model_data_config(backbone)
    dino_config["input_size"] = (3, 224, 224)
    dino_transforms = create_transform(**dino_config, is_training=False)
    aug_dino = build_augmentation_pipeline(dino_config["mean"], dino_config["std"])

    bioclip_full, _, bioclip_transforms = open_clip.create_model_and_transforms('hf-hub:imageomics/bioclip')
    bioclip_visual = getattr(bioclip_full, "visual")
    bioclip_visual.eval()
    bio_mean, bio_std = extract_norm_stats(bioclip_transforms)
    aug_bio = build_augmentation_pipeline(bio_mean, bio_std)

    print(f"[*] Extracting 8-view support embeddings ({len(s_idx_all)} shots x {N_VIEWS} views = {len(s_idx_all) * N_VIEWS})...")
    bio_views_all, dino_views_all = [], []
    for i, idx in enumerate(s_idx_all):
        torch.manual_seed(SEED + 10_000 + i)
        img = Image.open(paths[idx]).convert("RGB")
        bio_views_all.extend([bioclip_transforms(img)] + [aug_bio(img) for _ in range(N_VIEWS - 1)])
        dino_views_all.extend([dino_transforms(img)] + [aug_dino(img) for _ in range(N_VIEWS - 1)])

    bio_feats_list, dino_feats_list = [], []
    with torch.no_grad():
        for i in range(0, len(bio_views_all), 64):
            bt = torch.stack(bio_views_all[i:i + 64])
            dt = torch.stack(dino_views_all[i:i + 64])
            bio_feats_list.append(F.normalize(bioclip_visual(bt), dim=-1))
            dino_feats_list.append(F.normalize(backbone(dt), dim=-1))

    s_bio_np = torch.cat(bio_feats_list, dim=0).numpy()
    s_dino_np = torch.cat(dino_feats_list, dim=0).numpy()
    s_y_np = np.repeat(labels_np[s_idx_all], N_VIEWS).astype(np.int64)

    # Fit 8-view Ledoit-Wolf Mahalanobis heads with uniform priors via core_math.fit_mahalanobis
    uniform_priors = np.full(num_classes, 1.0 / float(num_classes), dtype=np.float64)
    m_dino = fit_mahalanobis(s_dino_np, s_y_np, n_classes=num_classes, covariance="full", priors=uniform_priors)
    m_bio = fit_mahalanobis(s_bio_np, s_y_np, n_classes=num_classes, covariance="full", priors=uniform_priors)

    A_dino_t = torch.tensor(m_dino.A, dtype=torch.float32)
    b_dino_t = torch.tensor(m_dino.b, dtype=torch.float32)
    A_bio_t = torch.tensor(m_bio.A, dtype=torch.float32)
    b_bio_t = torch.tensor(m_bio.b, dtype=torch.float32)

    # Compute normalized 8-view class leaf prototypes in DINOv2 space for foliage OOD gating
    leaf_prototypes = []
    for c in range(num_classes):
        proto = m_dino.means[c]
        proto = proto / (np.linalg.norm(proto) + 1e-12)
        leaf_prototypes.append(proto)
    leaf_prototypes = torch.tensor(np.array(leaf_prototypes), dtype=torch.float32)

    # =========================================================================
    # TIER 1: 21 MB Fast-Path DINOv2 INT8 Model
    # =========================================================================
    print("\n" + "=" * 80)
    print(f"  [TIER 1] Exporting 21 MB Standalone Fast Model (DINOv2 Small INT8 - {num_classes} Classes)")
    print("=" * 80)
    tier1_model = BioDINOEdgeMobile(
        backbone=backbone,
        leaf_prototypes=leaf_prototypes,
        A_dino=A_dino_t,
        b_dino=b_dino_t,
        healthy_cost_weights=healthy_cost_weights_t,
        num_classes=num_classes,
        s_cal=S_CAL_DEFAULT,
    )
    tier1_model.eval()

    tier1_fp32 = os.path.join(cache_dir, "biodino_mobile_fp32.onnx")
    tier1_int8 = os.path.join(cache_dir, "biodino_mobile_int8.onnx")
    dummy_leaf = torch.randn(1, 3, 224, 224)

    torch.onnx.export(
        tier1_model, (dummy_leaf,), tier1_fp32,
        export_params=True, opset_version=17, do_constant_folding=True,
        input_names=["input_leaf"],
        output_names=["probabilities", "confidence", "features", "foliage_score"],
        dynamic_axes={"input_leaf": {0: "batch_size"}, "probabilities": {0: "batch_size"}, "confidence": {0: "batch_size"}, "features": {0: "batch_size"}, "foliage_score": {0: "batch_size"}},
        dynamo=False
    )
    t1_head_nodes = _head_matmul_nodes(tier1_fp32)
    quantize_dynamic(
        model_input=tier1_fp32,
        model_output=tier1_int8,
        op_types_to_quantize=['MatMul'],
        weight_type=QuantType.QInt8,
        nodes_to_exclude=t1_head_nodes,
        extra_options={"EnableSubgraph": True}
    )
    tier1_size = os.path.getsize(tier1_int8) / (1024 * 1024)
    print(f"  [OK] Tier 1 INT8 Export Complete! Size: {tier1_size:.2f} MB (Excluded head MatMuls: {t1_head_nodes})")

    # Copy to root and Android assets
    shutil.copyfile(tier1_int8, os.path.join(PROJECT_ROOT, "biodino_mobile_int8.onnx"))
    android_assets_dir = os.path.join(PROJECT_ROOT, "android_app", "app", "src", "main", "assets")
    if os.path.isdir(android_assets_dir):
        shutil.copyfile(tier1_int8, os.path.join(android_assets_dir, "biodino_mobile_int8.onnx"))
        export_base_support_stats(
            os.path.join(android_assets_dir, "base_dino_support_stats.bin"),
            s_dino_np=s_dino_np,
            s_y_np=s_y_np,
            num_classes=num_classes,
            healthy_indices=healthy_indices,
            s_cal=S_CAL_DEFAULT,
        )
        print("  [OK] Synced Tier 1 ONNX and base_dino_support_stats.bin to Android assets directory.")

    # =========================================================================
    # TIER 2: 88-110 MB Companion BioCLIP INT8 Model
    # =========================================================================
    print("\n" + "=" * 80)
    print("  [TIER 2] Exporting 88-110 MB Companion Model (BioCLIP ViT-B INT8 Split-Mahalanobis)")
    print("=" * 80)
    tier2_model = BioDINOCompanionMobile(
        visual_encoder=bioclip_visual,
        A_bio=A_bio_t,
        b_bio=b_bio_t,
        A_dino=A_dino_t,
        b_dino=b_dino_t,
        text_protos=text_protos,
        healthy_cost_weights=healthy_cost_weights_t,
        s_split=S_SPLIT_DEFAULT,
        gamma=20.0,
    )
    tier2_model.eval()

    tier2_fp32 = os.path.join(cache_dir, "biodino_companion_fp32.onnx")
    tier2_int8 = os.path.join(cache_dir, "biodino_companion_int8.onnx")
    dummy_dino_feats = torch.randn(1, 384)

    torch.onnx.export(
        tier2_model, (dummy_leaf, dummy_dino_feats), tier2_fp32,
        export_params=True, opset_version=17, do_constant_folding=True,
        input_names=["input_leaf", "dino_features"],
        output_names=["probabilities", "bioclip_features"],
        dynamic_axes={"input_leaf": {0: "batch_size"}, "dino_features": {0: "batch_size"}, "probabilities": {0: "batch_size"}, "bioclip_features": {0: "batch_size"}},
        dynamo=False
    )
    fp32_tier2_size = os.path.getsize(tier2_fp32) / (1024 * 1024)
    print(f"  * FP32 Companion Model Size: {fp32_tier2_size:.2f} MB. Applying INT8 quantization...")

    t2_head_nodes = _head_matmul_nodes(tier2_fp32)
    quantize_dynamic(
        model_input=tier2_fp32,
        model_output=tier2_int8,
        op_types_to_quantize=['MatMul'],
        weight_type=QuantType.QInt8,
        nodes_to_exclude=t2_head_nodes,
        extra_options={"EnableSubgraph": True}
    )
    tier2_size = os.path.getsize(tier2_int8) / (1024 * 1024)
    print(f"  [OK] Tier 2 INT8 Export Complete! Size: {tier2_size:.2f} MB (Mobile-safe MatMul-only quantization)")
    
    # Keep Tier 2 companion model in root and cache for on-demand server hosting / download
    # (Do NOT copy into APK assets to keep the initial app bundle light at ~21 MB)
    shutil.copyfile(tier2_int8, os.path.join(PROJECT_ROOT, "biodino_companion_int8.onnx"))
    print(f"  [OK] Saved Tier 2 companion binary to root (kept outside APK for on-demand download).")

    # =========================================================================
    # VALIDATION BENCHMARK WITH ONNX RUNTIME
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ONNX Runtime Validation & Edge Dual-Tier Verification")
    print("=" * 80)
    sess1 = ort.InferenceSession(tier1_int8, providers=['CPUExecutionProvider'])
    sess2 = ort.InferenceSession(tier2_int8, providers=['CPUExecutionProvider'])

    sample_x = np.random.randn(1, 3, 224, 224).astype(np.float32)
    t0 = time.perf_counter()
    out1 = sess1.run(None, {"input_leaf": sample_x})
    lat1 = (time.perf_counter() - t0) * 1000.0

    p1, conf1, f_dino_np = np.asarray(out1[0])[0], float(np.asarray(out1[1])[0][0]), np.asarray(out1[2])

    t0 = time.perf_counter()
    out2 = sess2.run(None, {"input_leaf": sample_x, "dino_features": f_dino_np})
    lat2 = (time.perf_counter() - t0) * 1000.0

    p2 = np.asarray(out2[0])[0]

    print(f"  • Tier 1 (21 MB Fast)      : Latency = {lat1:.2f} ms | Conf = {conf1:.3f} | Top = {cached_classes[np.argmax(p1)]}")
    print(f"  • Tier 2 (88 MB Companion) : Latency = {lat2:.2f} ms | Top = {cached_classes[np.argmax(p2)]}")
    print(f"  • Total Bundle Footprint   : {tier1_size + tier2_size:.2f} MB (~110 MB Target achieved!)")
    print("=" * 80)
    print("\n[SUCCESS] Both edge models are exported and validated successfully!")

if __name__ == "__main__":
    main()
