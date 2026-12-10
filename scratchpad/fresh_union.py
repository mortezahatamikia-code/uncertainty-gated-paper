import random, sys, pathlib
import numpy as np

ROOT = pathlib.Path(r"E:\work\research-few-shot")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "experiments" / "quantization_accuracy"))
sys.path.insert(0, str(ROOT / "experiments" / "paper_rerun"))

from pipeline.data_engine import _list_images, resolve_plantdoc_paths

PD_ROOT = ROOT / "plantdoc_extracted" / "PlantDoc-Dataset-master"
train_dir, test_dir = resolve_plantdoc_paths(PD_ROOT)
tr_map = {d.name.replace(" ", "_"): d for d in train_dir.iterdir() if d.is_dir()}
te_map = {d.name.replace(" ", "_"): d for d in test_dir.iterdir() if d.is_dir()}
classes = sorted(set(tr_map) & set(te_map))
C = len(classes)

SEED = 42
K_SHOT = 5
tr_idx_c = {}
tr_paths = {}
for idx, cname in enumerate(classes):
    imgs = _list_images(tr_map[cname])
    tr_paths[idx] = [str(p) for p in imgs]
    tr_idx_c[idx] = list(range(len(imgs)))

rng_fix = random.Random(SEED)
rng_fr = random.Random(SEED)
union = set()
episodes = []
for _ in range(50):
    samp = rng_fix.sample(range(C), 5)
    si = []
    for o in samp:
        sh = tr_idx_c[o].copy()
        rng_fr.shuffle(sh)
        for i in sh[:K_SHOT]:
            si.append(tr_paths[o][i])
            union.add(tr_paths[o][i])
    episodes.append((samp, si))

n_test = sum(len(_list_images(te_map[c])) for c in classes)
print(f"classes={C}  test images={n_test}")
print(f"episodes={len(episodes)}  distinct fresh support leaves={len(union)}")
print(f"ONNX view-passes per precision = {len(union)*8 + n_test}")
print(f"canonical was 1316 view-passes -> 271s fp32 / 146s int8")
scale = (len(union)*8 + n_test) / 1316
print(f"scale factor vs canonical = {scale:.1f}x")
print(f"estimated fp32 = {271*scale/60:.1f} min, int8 = {146*scale/60:.1f} min")
