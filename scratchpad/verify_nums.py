import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

def load(p):
    return json.loads((base / p).read_text(encoding="utf-8"))

fb = load(r"paper_rerun\results\fair_baselines_2026-11-18.json")
aug = load(r"augmentation_sensitivity\results\augmentation_sensitivity.json")

print("=== fair_baselines: regime_11class_5shot (single-view) ===")
for k, v in fb["regime_11class_5shot"]["summary"].items():
    print(f"  {k:22s} mean={v['acc_mean']:.4f}  std={v['acc_std']:.4f}  PEAK={v['acc_peak']:.4f}")

print("\n=== fair_baselines: regime_5way_5shot (single-view) ===")
for k, v in fb["regime_5way_5shot"]["summary"].items():
    print(f"  {k:22s} mean={v['acc_mean']:.4f}  std={v['acc_std']:.4f}  PEAK={v['acc_peak']:.4f}")

print("\n=== augmentation_sensitivity: summary per condition ===")
s = aug.get("summary") or {}
for cond, obj in s.items():
    if isinstance(obj, dict):
        parts = []
        for metric in ("ind_acc_pct", "tr_acc_pct", "lw_alpha", "cov_cond"):
            if metric in obj and isinstance(obj[metric], dict):
                m = obj[metric]
                parts.append(f"{metric}: {m.get('mean', float('nan')):.4f}±{m.get('std', float('nan')):.4f}")
        if parts:
            print(f"  {cond:12s} " + " | ".join(parts))
