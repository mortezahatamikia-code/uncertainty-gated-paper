import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

d = json.loads((base / r"paper_rerun\results\plantdoc_5way_50ep_2026-11-29.json").read_text(encoding="utf-8"))
def find(o, target, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if target in k.lower() and isinstance(v, dict):
                acc = v.get("acc", {})
                print(f"  {path}.{k}: acc mean={acc.get('mean')} std={acc.get('std')}")
            find(v, target, f"{path}.{k}" if path else k)
print("=== plantdoc_5way_50ep_2026-11-29: transductive / inductive / fisher ===")
for t in ("transductive", "inductive", "fisher", "static_blend"):
    find(d, t)

print("\n=== plantdoc_consistent_2026-11-23 ===")
p2 = base / r"paper_rerun\results\plantdoc_consistent_2026-11-23.json"
if p2.exists():
    d2 = json.loads(p2.read_text(encoding="utf-8"))
    def walk(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items(): walk(v, f"{path}.{k}" if path else k)
        elif isinstance(o, list):
            pass
        else:
            if isinstance(o, (int, float)) and any(s in path.lower() for s in ("mean", "acc")):
                print(f"  {path} = {o}")
    walk(d2)
