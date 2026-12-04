import json, pathlib, re
from collections import defaultdict

hits = json.loads(pathlib.Path(r"E:\work\research-few-shot\scratchpad\quant.json").read_text(encoding="utf-8"))

def norm(v):
    return v.replace("{", "").replace("}", "").replace(",", "")

# group numbers that are near-equal (same value at different precision) for the SAME unit
byunit = defaultdict(list)
for h in hits:
    byunit[h["unit"]].append(h)

print("=== PRECISION MISMATCHES: same quantity, different rounding ===\n")
# known quantity clusters: look for values that are equal when rounded to 1 decimal
groups = defaultdict(list)
for h in hits:
    v = norm(h["val"])
    try:
        fv = float(v)
    except ValueError:
        continue
    if fv > 10:  # percentages, ms, MB
        groups[round(fv, 1)].append(h)

for key in sorted(groups):
    members = groups[key]
    vals = sorted({norm(m["val"]) for m in members})
    units = sorted({m["unit"] for m in members})
    if len(vals) > 1:
        # may be coincidence; print for manual check
        print(f"  ~{key}: {vals}  units={units}")
        for m in members[:6]:
            print(f"      {m['file']}:{m['line']}  {m['val']} {m['unit']}   ...{m['ctx'][:130]}...")
        print()
