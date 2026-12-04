import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

cb = json.loads((base / r"baseline_comparison\controlled_baseline_results.json").read_text(encoding="utf-8"))
print("=== controlled_baseline_results.json (provenance of tab:comparative) ===")
for regime in ("regime_11class", "regime_5way_1shot", "regime_5way_5shot"):
    if regime in cb:
        print(f"\n-- {regime} --")
        for k, v in cb[regime].get("summary", {}).items():
            print(f"  {k:20s} {v.get('acc_mean'):8.4f} ± {v.get('acc_std'):.4f}  (peak {v.get('acc_peak'):.4f})")
for k in cb:
    if k.startswith("regime") and k not in ("regime_11class", "regime_5way_1shot", "regime_5way_5shot"):
        print(f"\n-- {k} --")
        for kk, vv in cb[k].get("summary", {}).items():
            print(f"  {kk:20s} {vv.get('acc_mean'):8.4f} ± {vv.get('acc_std'):.4f}")

aug = json.loads((base / r"augmentation_sensitivity\results\augmentation_sensitivity.json").read_text(encoding="utf-8"))
print("\n=== augmentation_sensitivity: top-level keys ===")
print(list(aug.keys()))
for key in aug:
    v = aug[key]
    if isinstance(v, dict) and "mean" in str(v)[:400] and any(x in key.lower() for x in ("sum", "agg", "overall")):
        print(f"\n-- {key} --")
        for cond, mm in v.items():
            if isinstance(mm, dict):
                print(f"  {cond}: {json.dumps(mm)[:300]}")
