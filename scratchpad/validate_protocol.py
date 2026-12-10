import sys, random, pathlib
import numpy as np
import torch

ROOT = pathlib.Path(r"E:\work\research-few-shot")
for p in (str(ROOT), str(ROOT / "pipeline"), str(ROOT / "experiments/paper_rerun"),
          str(ROOT / "experiments/quantization_accuracy")):
    sys.path.insert(0, p)

from run_cascade_b070_matched import PD_HEALTHY_NAMES, eval_episode, species_of
from run_split_mahal_quantization import CONFIGS

PD_CACHE = ROOT / "cache_artifacts" / "pd_official_8view_embeddings.pt"
cache = torch.load(PD_CACHE, map_location="cpu", weights_only=False)
print("keys:", [k for k in cache.keys()][:20])

classes = list(cache["classes"]); C = len(classes)
tr_y = cache["train_labels"].numpy().astype(int)
te_y = cache["test_labels"].numpy().astype(int)
tr_bio8 = cache["train_bio_8view"]; tr_dino8 = cache["train_dino_8view"]
te_bio, te_dino, tp = cache["test_bio"], cache["test_dino"], cache["text_protos"]

tr_idx_c = [np.where(tr_y == c)[0].tolist() for c in range(C)]
te_idx_c = [np.where(te_y == c)[0].tolist() for c in range(C)]
h_27 = [i for i, c in enumerate(classes) if c in PD_HEALTHY_NAMES]
sp_27 = np.array([species_of(c) for c in classes])

SEED, K, NV = 42, 5, 8
rng_fix = random.Random(SEED); rng_fr = random.Random(SEED)
recs = []
for _ in range(50):
    samp = rng_fix.sample(range(C), 5)
    cmap = {o: l for l, o in enumerate(samp)}
    sub_c = [classes[o] for o in samp]
    sub_h = [i for i, c in enumerate(sub_c) if c in PD_HEALTHY_NAMES]
    sub_sp = np.array([species_of(c) for c in sub_c])
    qi = np.concatenate([te_idx_c[o] for o in samp])
    qy = np.array([cmap[v] for v in te_y[qi]], dtype=np.int64)

    si, sy = [], []
    for o in samp:
        sh = tr_idx_c[o].copy(); rng_fr.shuffle(sh)
        si.extend(sh[:K]); sy.extend([cmap[o]] * K)
    idx = np.array(si)
    sy_t = torch.repeat_interleave(torch.tensor(sy, dtype=torch.long), NV)
    res = eval_episode(
        tr_bio8[idx].reshape(-1, 512), tr_dino8[idx].reshape(-1, 384), sy_t,
        te_bio[qi], te_dino[qi], qy, tp[samp], 5, sub_h, sub_sp, 1, 2, None,
    )
    recs.append({k: res[k] for k in CONFIGS})

import collections
print("\n=== reproduced fresh-support (cached FP32) ===")
for cfg in ("tier1_mahal_cal_b070", "split_ind_b070", "split_tr_b070", "casc_b070_t090_nohf"):
    vals = [r[cfg]["acc"] for r in recs]
    print(f"  {cfg:<24} acc={np.mean(vals):.2f} ± {np.std(vals):.2f}")
print("\nExpected from manuscript Table 6: split_tr=84.91, casc=84.13")
