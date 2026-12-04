import json, pathlib, numpy as np

base = pathlib.Path(r"E:\work\research-few-shot\experiments")
bs = json.loads((base / "paper_rerun/results/laplacianshot_streaming_2026-11-18.json").read_text(encoding="utf-8"))
aug = json.loads((base / "augmentation_sensitivity/results/augmentation_sensitivity_2026-12-04.json").read_text(encoding="utf-8"))
old_aug = json.loads((base / "augmentation_sensitivity/results/augmentation_sensitivity.json").read_text(encoding="utf-8"))
fb = json.loads((base / "paper_rerun/results/fair_baselines_2026-11-18.json").read_text(encoding="utf-8"))

ours = bs["per_episode"]["ours"]
print("=== batchsize 'ours' (8 episodes, 600 queries each) ===")
print("  per-episode:", ours)
print(f"  mean={np.mean(ours):.4f}  std(pop)={np.std(ours):.4f}  std(samp)={np.std(ours,ddof=1):.4f}  n={len(ours)}")

print("\n=== the canonical 30-episode transductive means ===")
v8 = aug["conditions"]["views8"]["per_episode"]
print(f"  aug 2026-12-04 v=8 (re-encode): mean={np.mean([e['tr_acc_pct'] for e in v8]):.4f}")
print(f"  fair_baselines (cache, 30 ep):  mean={np.mean([e['biodino_transductive']['acc'] for e in fb['regime_11class_5shot']['per_episode']]):.4f}")

print("\n=== first 8 episodes of the canonical run (same seed rule 42+ep*17) ===")
first8 = [e["biodino_transductive"]["acc"] for e in fb["regime_11class_5shot"]["per_episode"][:8]]
print("  fair_baselines first 8:", [round(x,2) for x in first8])
print(f"  mean={np.mean(first8):.4f}")

print("\n=== do the batchsize 'ours' episodes match ANY canonical episode? ===")
all30 = [e["biodino_transductive"]["acc"] for e in fb["regime_11class_5shot"]["per_episode"]]
for i, v in enumerate(ours):
    match = [j for j, c in enumerate(all30) if abs(c - v) < 1e-9]
    print(f"  ep{i}: {v:8.3f}  matches canonical episodes: {match if match else 'NONE'}")
