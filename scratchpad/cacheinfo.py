import numpy as np, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
cd = base / "experiments/quantization_accuracy/results/onnx_feature_cache"
for f in ("pd_official_seed42_fp32.npz", "pd_official_seed42_int8.npz",
          "plantvillage_seed42_fp32.npz", "plantvillage_seed42_int8.npz"):
    d = np.load(cd / f)
    sec = float(d["seconds"][0]) if "seconds" in d else None
    print(f"{f:<34} extraction={sec}s  sd={d['sd'].shape} qd={d['qd'].shape} views_sup={d['sd'].shape[1] if d['sd'].ndim>1 else '?'}")

# how many images total: sd rows / n_views
d = np.load(cd / "pd_official_seed42_fp32.npz")
print("\nPD official: support images =", d["sd"].shape[0] // 8, " query images =", d["qd"].shape[0])
print("=> total image-passes per precision =", (d["sd"].shape[0] + d["qd"].shape[0]) // 8)
