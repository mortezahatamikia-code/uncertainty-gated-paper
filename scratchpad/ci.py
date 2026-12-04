import json, pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_27way_30seed_and_cropguided_2026-11-30.json").read_text(encoding="utf-8"))
s = d["plantdoc_27way_30seed"]["summary_252"]

print("=== full acc dicts ===")
for m in ("static_blend", "fisher_trans_w1", "cascaded_w1"):
    print(f"  {m}: {json.dumps(s[m]['acc'])}")

print("\n=== README title / citation section ===")
rd = (base / "README.md").read_text(encoding="utf-8", errors="replace")
for ln, l in enumerate(rd.split("\n")[:60], 1):
    if l.strip():
        print(f"  {ln}: {l.strip()[:150]}")
