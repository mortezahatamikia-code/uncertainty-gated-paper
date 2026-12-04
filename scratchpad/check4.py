import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

p = base / r"paper_rerun\results\plantdoc_5way_50ep_2026-11-29.json"
d = json.loads(p.read_text(encoding="utf-8"))
print("=== plantdoc_5way_50ep keys ===")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        pass
    else:
        if any(s in path.lower() for s in ("acc", "mean", "transduct", "ind", "fixed", "fresh")):
            print(f"  {path} = {o}")
walk(d)

print("\n=== search all result files for tau-sweep style numbers (59.78, 31.56, 4.09) ===")
for f in base.rglob("*.json"):
    try:
        t = f.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    hits = [s for s in ("59.78", "31.56", "4.09", "101.91", "131.46", "160.24") if s in t]
    if hits:
        print(f"  {f.relative_to(base)} -> {hits}")
