import json, pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_27way_30seed_and_cropguided_2026-11-30.json").read_text(encoding="utf-8"))

s = d["plantdoc_27way_30seed"]["summary_252"]
print("=== summary_252 keys ===")
for k in s:
    print(" ", k, "->", list(s[k].keys()) if isinstance(s[k], dict) else type(s[k]).__name__)

print("\n=== accuracy / f1 / fnr / cross / ece per method (mean, std) ===")
for m, v in s.items():
    if isinstance(v, dict):
        out = []
        for metric in ("acc", "f1", "fnr", "cross_species", "ece"):
            if metric in v and isinstance(v[metric], dict):
                out.append(f"{metric}={v[metric]['mean']:.2f}±{v[metric]['std']:.2f}")
        print(f"  {m}: " + ", ".join(out))

print("\n=== paired stats ===")
for k, v in d["plantdoc_27way_30seed"]["paired"].items():
    print(f"\n  {k}:")
    print("   ", json.dumps(v))

print("\n=== sanitized 246 ===")
s2 = d["plantdoc_27way_30seed"]["summary_246_sanitized"]
for m, v in s2.items():
    if isinstance(v, dict) and "acc" in v:
        print(f"  {m}: acc={v['acc']['mean']:.2f}±{v['acc']['std']:.2f}")

print("\n=== eq numbers around calibration in 04_experimental_setup ===")
txt = (base / "paper/sections/04_experimental_setup.tex").read_text(encoding="utf-8")
for ln, l in enumerate(txt.split("\n"), 1):
    if "ECE" in l and "sum" in l:
        print(f"  line {ln}: {re.sub(r'o', 'o', l)[:250]}")
