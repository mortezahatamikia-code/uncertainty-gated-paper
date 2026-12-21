"""
MorphoPath-Edge: Simplified Foliar-Pathology Dual Inference Engine.
Core architecture only (overfit/dead tweaks removed):
  1. 4 Macro-Botanical Archetype Routing (DINOv2 prototypes)
  2. Tukey Signed Power Transform + Leak-Free Rectification
     - rectification_mode="inductive" (default): uses support means (B=1 == B=N)
     - rectification_mode="transductive": uses explicit running mean or query-batch mean (fallback to support mean when B=1)
     - rectification_mode="none": no mean subtraction
  3. Split-Backbone Prototype Similarity (w_bio BioCLIP + (1 - w_bio) DINOv2)
  4. Intra-Archetype Ledoit-Wolf Shrunk Fisher LDA + Bayesian Archetype Prior
  5. Optional Bayesian Healthy-Class Prior (beta_h) for FNR/FPR trade-off
"""

from __future__ import annotations
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from pipeline_morphopath.morphopath_types import MorphoPathOutput, build_morphopath_output
from pipeline_morphopath.morphopath_archetypes import (
    ARCHETYPE_NAMES, DEFAULT_ARCHETYPE_MAP, infer_archetype_for_class, is_healthy_leaf_name,
)
from pipeline_morphopath.morphopath_math import (
    l2_normalize, tukey_power_transform, center_and_normalize, softmax_prob,
    calculate_differential_confidence, fit_shrunk_lda, compute_prototypes,
)
from pipeline_morphopath.morphopath_eval import evaluate_engine, compute_clinical_metrics, compute_archetype_metrics


class MorphoPathEngine:
    """Simplified, leak-free MorphoPath-Edge dual inference engine."""

    def __init__(
        self, bioclip_dim: int = 512, dinov2_dim: int = 384, shrinkage: Union[float, str] = 0.60,
        router_temp: float = 12.0, vis_temp: float = 15.0, text_temp: float = 30.0, w_vis: float = 1.0,
        alpha_bayes: float = 1.0, w_bio: Optional[float] = 0.65,
        beta_bayes: float = 0.20, w_lda: float = 0.30, beta_h: float = 1.0,
        micro_prototypes: Optional[np.ndarray] = None, class_names: Optional[List[str]] = None,
        archetype_map: Optional[Dict[str, int]] = None,
        rectification_mode: str = "inductive", enable_rectification: Optional[bool] = None,
        enable_router: bool = True, enable_hard_argmax: bool = False,
        enable_fast_exit: bool = False, fast_exit_conf: float = 0.95, fast_exit_margin: float = 0.60,
    ):
        if enable_rectification is False:
            rectification_mode = "none"
        if rectification_mode not in ("inductive", "transductive", "none"):
            raise ValueError(f"Invalid rectification_mode={rectification_mode!r}; expected 'inductive', 'transductive', or 'none'.")
        self.bioclip_dim, self.dinov2_dim = bioclip_dim, dinov2_dim
        self.joint_dim = bioclip_dim + dinov2_dim
        self.shrinkage, self.router_temp, self.vis_temp, self.text_temp = shrinkage, router_temp, vis_temp, text_temp
        self.w_vis, self.alpha_bayes, self.w_bio = w_vis, alpha_bayes, w_bio
        self.beta_bayes, self.w_lda, self.beta_h = beta_bayes, w_lda, beta_h
        self.rectification_mode = rectification_mode
        self.enable_rectification = rectification_mode != "none"
        self.enable_router, self.enable_hard_argmax = enable_router, enable_hard_argmax
        self.enable_fast_exit, self.fast_exit_conf, self.fast_exit_margin = enable_fast_exit, fast_exit_conf, fast_exit_margin

        self.micro_prototypes: Any = l2_normalize(micro_prototypes) if micro_prototypes is not None else None
        self.class_names, self.archetype_map = class_names or [], archetype_map or DEFAULT_ARCHETYPE_MAP
        self.is_fitted = False
        self.class_to_arch: Any = None
        self.healthy_indices: List[int] = []
        self.arch_protos_dino: Any = None
        self.mu_s: Any = None
        self.mu_s_bio: Any = None
        self.mu_s_dino: Any = None
        self.protos_rect: Any = None
        self.protos_bio_rect: Any = None
        self.protos_dino_rect: Any = None
        self.lda_clfs: Dict[int, Tuple[LinearDiscriminantAnalysis, np.ndarray]] = {}
        self.n_classes = 0

    def _split_features(
        self, features: np.ndarray, bioclip_features: Optional[np.ndarray] = None, dinov2_features: Optional[np.ndarray] = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        if bioclip_features is not None and dinov2_features is not None:
            return bioclip_features, dinov2_features
        if features.shape[-1] == self.joint_dim:
            return features[:, : self.bioclip_dim], features[:, self.bioclip_dim :]
        raise ValueError(f"Expected joint dimension {self.joint_dim}, got {features.shape[-1]}")

    def _center_queries(
        self, x: np.ndarray, support_mean: np.ndarray, running_mean: Optional[np.ndarray] = None
    ) -> np.ndarray:
        if self.rectification_mode == "none":
            return x
        if self.rectification_mode == "inductive":
            return l2_normalize(x - support_mean)
        # transductive: never collapse a single-leaf query (B=1) to zero vector
        if running_mean is not None:
            mu = running_mean
        elif len(x) > 1:
            mu = x.mean(axis=0, keepdims=True)
        else:
            mu = support_mean
        return l2_normalize(x - mu)

    def fit(
        self, support_features: np.ndarray, support_labels: np.ndarray,
        support_bioclip: Optional[np.ndarray] = None, support_dino: Optional[np.ndarray] = None,
        class_names: Optional[List[str]] = None, micro_prototypes: Optional[np.ndarray] = None,
    ) -> MorphoPathEngine:
        if class_names is not None: self.class_names = class_names
        if micro_prototypes is not None: self.micro_prototypes = l2_normalize(micro_prototypes)
        self.n_classes = len(self.class_names) if self.class_names else int(np.max(support_labels) + 1)
        if not self.class_names: self.class_names = [f"class_{i}" for i in range(self.n_classes)]
        self.class_to_arch = np.array([self.archetype_map.get(c, infer_archetype_for_class(c)) for c in self.class_names])
        self.healthy_indices = [i for i, c in enumerate(self.class_names) if is_healthy_leaf_name(c)]

        sup_bio, sup_dino = self._split_features(support_features, support_bioclip, support_dino)
        sup_arch = self.class_to_arch[support_labels]

        # 1. Macro-Botanical Router Prototypes (4 archetypes)
        arch_protos = [
            sup_dino[sup_arch == a].mean(axis=0) if np.any(sup_arch == a) else np.zeros(self.dinov2_dim, dtype=np.float32)
            for a in range(4)
        ]
        self.arch_protos_dino = l2_normalize(np.stack(arch_protos))

        # 2. Tukey Power Transform & Support-Mean Centering
        sup_joint = tukey_power_transform(np.concatenate([sup_bio, sup_dino], axis=-1))
        if self.rectification_mode != "none":
            sup_cent, self.mu_s = center_and_normalize(sup_joint)
        else:
            sup_cent, self.mu_s = sup_joint, np.zeros((1, self.joint_dim), dtype=np.float32)
        self.protos_rect = compute_prototypes(sup_cent, support_labels, self.n_classes)

        # 3. Decoupled Subspace Prototypes
        if self.w_bio is not None:
            sb, sd = tukey_power_transform(sup_bio), tukey_power_transform(sup_dino)
            if self.rectification_mode != "none":
                sbc, self.mu_s_bio = center_and_normalize(sb)
                sdc, self.mu_s_dino = center_and_normalize(sd)
            else:
                sbc, self.mu_s_bio = sb, np.zeros((1, self.bioclip_dim), dtype=np.float32)
                sdc, self.mu_s_dino = sd, np.zeros((1, self.dinov2_dim), dtype=np.float32)
            self.protos_bio_rect = compute_prototypes(sbc, support_labels, self.n_classes)
            self.protos_dino_rect = compute_prototypes(sdc, support_labels, self.n_classes)
        else:
            self.protos_bio_rect = self.protos_dino_rect = None
            self.mu_s_bio = self.mu_s_dino = None

        # 4. Regularized Shrunk Fisher LDA per Archetype
        self.lda_clfs = {}
        for a in range(4):
            cands = np.where(self.class_to_arch == a)[0]
            mask_sup_a = (sup_arch == a)
            if len(cands) <= 1 or not np.any(mask_sup_a):
                continue
            local_map = {c: i for i, c in enumerate(cands)}
            y_loc = np.array([local_map[y] for y in support_labels[mask_sup_a]])
            if len(np.unique(y_loc)) >= 2:
                self.lda_clfs[a] = (fit_shrunk_lda(sup_cent[mask_sup_a], y_loc, shrinkage=self.shrinkage), cands)
        self.is_fitted = True
        return self

    def forward(
        self, query_features: np.ndarray, query_bioclip: Optional[np.ndarray] = None,
        query_dino: Optional[np.ndarray] = None,
        field_running_mean: Optional[np.ndarray] = None,
        bio_running_mean: Optional[np.ndarray] = None,
        dino_running_mean: Optional[np.ndarray] = None,
    ) -> MorphoPathOutput:
        if not self.is_fitted:
            raise RuntimeError("MorphoPathEngine must be fitted via .fit() before inference.")
        qry_bio, qry_dino = self._split_features(query_features, query_bioclip, query_dino)
        n_queries = len(qry_bio)

        # 1. Foliar Archetype Routing
        if self.enable_router:
            p_arch = softmax_prob(l2_normalize(qry_dino) @ self.arch_protos_dino.T, temp=self.router_temp)
            pred_arch = p_arch.argmax(axis=-1)
        else:
            p_arch, pred_arch = np.full((n_queries, 4), 0.25, dtype=np.float32), np.zeros(n_queries, dtype=np.int64)

        # 2. Leak-Free Tukey Centering
        qry_joint = query_features if query_features.shape[-1] == self.joint_dim else np.concatenate([qry_bio, qry_dino], axis=-1)
        qry_jt = tukey_power_transform(qry_joint)
        qry_cent = self._center_queries(qry_jt, self.mu_s, field_running_mean)

        # 3. Decoupled Subspace Similarities
        if self.w_bio is not None and self.protos_bio_rect is not None:
            qb, qd = tukey_power_transform(qry_bio), tukey_power_transform(qry_dino)
            qbc = self._center_queries(qb, self.mu_s_bio, bio_running_mean)
            qdc = self._center_queries(qd, self.mu_s_dino, dino_running_mean)
            sims_rect = self.w_bio * (qbc @ self.protos_bio_rect.T) + (1.0 - self.w_bio) * (qdc @ self.protos_dino_rect.T)
        else:
            sims_rect = qry_cent @ self.protos_rect.T

        p_vis = softmax_prob(sims_rect, temp=self.vis_temp)

        # Optional fast-exit
        if self.enable_fast_exit:
            ranked = np.argsort(-p_vis, axis=-1)
            p1 = p_vis[np.arange(n_queries), ranked[:, 0]]
            p2 = p_vis[np.arange(n_queries), ranked[:, 1]]
            if np.all((p1 >= self.fast_exit_conf) & ((p1 - p2) >= self.fast_exit_margin)):
                return build_morphopath_output(sims_rect, p_vis, pred_arch, p_arch, self.class_names, self.n_classes)

        p_comb = p_vis.copy()
        if self.micro_prototypes is not None and self.w_vis < 1.0:
            p_txt = softmax_prob(l2_normalize(qry_bio) @ self.micro_prototypes.T, temp=self.text_temp)
            p_comb = self.w_vis * p_vis + (1.0 - self.w_vis) * p_txt

        # 4. Bayesian Archetype Prior
        if self.beta_bayes > 0.0 and self.enable_router:
            p_comb = p_comb * (p_arch[:, self.class_to_arch] ** self.beta_bayes)
            p_comb /= (p_comb.sum(axis=-1, keepdims=True) + 1e-12)

        # 5. Intra-Archetype Shrunk Fisher LDA
        if self.w_lda > 0.0 and len(self.lda_clfs) > 0:
            p_lda = np.zeros((n_queries, self.n_classes), dtype=np.float32)
            for a, (clf, cands) in self.lda_clfs.items():
                p_lda[:, cands] = p_arch[:, a : a + 1] * clf.predict_proba(qry_cent)
            p_comb = (1.0 - self.w_lda) * p_comb + self.w_lda * p_lda

        if self.enable_hard_argmax and self.enable_router:
            p_comb = np.where(self.class_to_arch[None, :] != pred_arch[:, None], 0.0, p_comb)
            p_comb /= (p_comb.sum(axis=-1, keepdims=True) + 1e-12)

        # 6. Optional Bayesian Healthy-Class Cost Weighting (FNR/FPR trade-off)
        if self.beta_h != 1.0 and self.healthy_indices:
            p_comb = p_comb.copy()
            p_comb[:, self.healthy_indices] *= float(self.beta_h)
            p_comb /= (p_comb.sum(axis=-1, keepdims=True) + 1e-12)

        return build_morphopath_output(
            sims_rect=sims_rect, p_comb=p_comb, pred_arch=pred_arch, p_arch=p_arch,
            class_names=self.class_names, n_classes=self.n_classes,
        )

    def predict(self, query_features: np.ndarray, query_bioclip: Optional[np.ndarray] = None, query_dino: Optional[np.ndarray] = None) -> np.ndarray:
        return self.forward(query_features, query_bioclip, query_dino).top1_preds

    def predict_proba(self, query_features: np.ndarray, query_bioclip: Optional[np.ndarray] = None, query_dino: Optional[np.ndarray] = None) -> np.ndarray:
        return self.forward(query_features, query_bioclip, query_dino).probabilities

    def evaluate(self, query_features: np.ndarray, query_labels: np.ndarray, query_bioclip: Optional[np.ndarray] = None, query_dino: Optional[np.ndarray] = None) -> Dict[str, Any]:
        return evaluate_engine(self, query_features, query_labels, query_bioclip, query_dino)


MorphoPathClassifier = MorphoPathEngine

__all__ = [
    "ARCHETYPE_NAMES", "DEFAULT_ARCHETYPE_MAP", "MorphoPathClassifier", "MorphoPathEngine",
    "MorphoPathOutput", "build_morphopath_output", "calculate_differential_confidence",
    "center_and_normalize", "compute_archetype_metrics", "compute_clinical_metrics",
    "compute_prototypes", "evaluate_engine", "fit_shrunk_lda", "infer_archetype_for_class",
    "is_healthy_leaf_name", "l2_normalize", "softmax_prob", "tukey_power_transform",
]

if __name__ == "__main__":
    from tests_morphopath.test_morphopath_engine import run_all_tests
    run_all_tests()
