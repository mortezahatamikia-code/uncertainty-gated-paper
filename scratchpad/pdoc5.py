import json, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_5way_50ep_2026-11-29.json").read_text(encoding="utf-8"))

def walk(o, path="", depth=0):
    if depth > 3:
        return
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                print("  " * depth + f"{k}: <{type(v).__name__} len={len(v)}>")
                walk(v, path + "/" + k, depth + 1)
            else:
                print("  " * depth + f"{k} = {v}")
    elif isinstance(o, list) and o:
        print("  " * depth + f"[0] sample: {json.dumps(o[0])[:300]}")

walk(d)
