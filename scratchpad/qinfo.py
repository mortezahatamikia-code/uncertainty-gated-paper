import json, pathlib, os

base = pathlib.Path(r"E:\work\research-few-shot")
q = base / "experiments/quantization_accuracy/results/quantization_split_mahal_b070_2026-12-06.json"
d = json.loads(q.read_text(encoding="utf-8"))
print("runtime_s:", d.get("runtime_s"))
print("sections:", [k for k in d if isinstance(d[k], dict)])

print("\n=== 5way fixed summary (selected) ===")
s = d["pd_official_5way_fixed"]
for prec in ("fp32", "int8"):
    src = s[prec]["summary"] if "summary" in s[prec] else s[prec]
    for cfg in ("tier1_mahal_cal_b070", "split_ind_b070", "split_tr_b070", "casc_b070_t090_nohf", "static_blend_b070"):
        if cfg in src:
            a = src[cfg]["acc"]
            acc = a["mean"] if isinstance(a, dict) else a
            print(f"  {prec:<5} {cfg:<24} acc={acc:.2f}")

print("\n=== onnx cache files ===")
cd = base / "experiments/quantization_accuracy/results/onnx_feature_cache"
if cd.exists():
    for f in sorted(cd.iterdir()):
        print(f"  {f.name:<42} {f.stat().st_size/1e6:8.1f} MB")
else:
    print("  no cache dir")
