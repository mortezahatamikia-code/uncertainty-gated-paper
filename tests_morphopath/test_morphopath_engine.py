"""Unit tests for the simplified, leak-free MorphoPathEngine."""

from __future__ import annotations
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pipeline_morphopath.morphopath_engine import MorphoPathEngine


def _make_synthetic(seed: int = 0):
    rng = np.random.default_rng(seed)
    class_names = [
        "Apple_leaf", "Apple_Scab_Leaf",
        "Corn_Gray_leaf_spot", "Corn_rust_leaf",
        "grape_leaf", "grape_leaf_black_rot",
        "Tomato_leaf", "Tomato_Early_blight_leaf",
    ]
    n_c, k, n_q = len(class_names), 5, 16
    centers_b = rng.normal(size=(n_c, 512)).astype(np.float32) * 0.5
    centers_d = rng.normal(size=(n_c, 384)).astype(np.float32) * 0.5
    sb = np.vstack([centers_b[c] + 0.1 * rng.normal(size=(k, 512)).astype(np.float32) for c in range(n_c)])
    sd = np.vstack([centers_d[c] + 0.1 * rng.normal(size=(k, 384)).astype(np.float32) for c in range(n_c)])
    sy = np.repeat(np.arange(n_c), k)
    qb = np.vstack([centers_b[c] + 0.15 * rng.normal(size=(2, 512)).astype(np.float32) for c in range(n_c)])
    qd = np.vstack([centers_d[c] + 0.15 * rng.normal(size=(2, 384)).astype(np.float32) for c in range(n_c)])
    qy = np.repeat(np.arange(n_c), 2)
    assert len(qy) == n_q
    return sb, sd, sy, qb, qd, qy, class_names


def run_all_tests() -> None:
    sb, sd, sy, qb, qd, qy, cn = _make_synthetic()
    sj, qj = np.concatenate([sb, sd], axis=-1), np.concatenate([qb, qd], axis=-1)

    # 1. Inductive B=1 == B=N invariance (zero query-batch leakage)
    eng = MorphoPathEngine(rectification_mode="inductive", class_names=cn).fit(sj, sy, sb, sd)
    p_batch = eng.predict_proba(qj, qb, qd)
    p_single = np.vstack([eng.predict_proba(qj[i:i+1], qb[i:i+1], qd[i:i+1]) for i in range(len(qy))])
    assert np.allclose(p_batch, p_single, atol=1e-5), f"Inductive B=1 != B=N (max diff={np.abs(p_batch-p_single).max()})"
    assert np.allclose(p_batch.sum(axis=-1), 1.0, atol=1e-5)
    assert (p_batch.argmax(axis=-1) == qy).mean() > 0.8

    # 2. Transductive mode does not collapse at B=1
    eng_t = MorphoPathEngine(rectification_mode="transductive", class_names=cn).fit(sj, sy, sb, sd)
    p_t1 = eng_t.predict_proba(qj[:1], qb[:1], qd[:1])
    assert np.all(np.isfinite(p_t1)) and np.allclose(p_t1.sum(axis=-1), 1.0, atol=1e-5)
    assert np.allclose(p_t1, p_single[:1], atol=1e-5), "Transductive B=1 must fall back to support mean"

    # 3. None mode B=1 == B=N
    eng_n = MorphoPathEngine(rectification_mode="none", class_names=cn).fit(sj, sy, sb, sd)
    pn_b = eng_n.predict_proba(qj, qb, qd)
    pn_s = np.vstack([eng_n.predict_proba(qj[i:i+1], qb[i:i+1], qd[i:i+1]) for i in range(len(qy))])
    assert np.allclose(pn_b, pn_s, atol=1e-5)

    # 4. beta_h monotonically reduces healthy posteriors
    eng_h = MorphoPathEngine(rectification_mode="inductive", beta_h=0.70, class_names=cn).fit(sj, sy, sb, sd)
    ph = eng_h.predict_proba(qj, qb, qd)
    h_idx = eng_h.healthy_indices
    assert len(h_idx) == 3
    assert np.allclose(ph.sum(axis=-1), 1.0, atol=1e-5)
    assert ph[:, h_idx].sum() <= p_batch[:, h_idx].sum() + 1e-6

    print("[PASS] All simplified MorphoPathEngine tests passed (B=1==B=N, transductive fallback, none mode, beta_h).")


if __name__ == "__main__":
    run_all_tests()
