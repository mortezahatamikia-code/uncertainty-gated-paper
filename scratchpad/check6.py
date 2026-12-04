import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

# 1) tau sweep block in analysis_8view?
a = json.loads((base / r"paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json").read_text(encoding="utf-8"))
print("analysis_8view top keys:", list(a.keys()))
for k in a:
    if "tau" in k.lower() or "sweep" in k.lower() or "thresh" in k.lower():
        print(f"  {k} -> {json.dumps(a[k])[:800]}")

# 2) transductive sensitivity values anywhere?
need = ["97.97", "98.10", "98.24", "97.12", "96.43", "95.85"]
print("\n=== search transductive_sensitivity / full-pipeline numbers ===")
for f in base.rglob("*.json"):
    try: s = f.read_text(encoding="utf-8", errors="replace")
    except Exception: continue
    hits = [n for n in need if n in s]
    if hits:
        print(f"  {f.relative_to(base)} -> {hits}")

# 3) plantdoc_consistent stds
p = base / r"paper_rerun\results\plantdoc_consistent_2026-11-23.json"
d = json.loads(p.read_text(encoding="utf-8"))
print("\n=== plantdoc_consistent 5way ===")
print(json.dumps({k: v for k, v in d["5way"].items() if isinstance(v, dict)}, indent=1)[:1200])
