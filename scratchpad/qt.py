import json, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
p = base / "experiments/quantization_accuracy/results/quantization_split_mahal_b070_2026-12-06.json"
d = json.loads(p.read_text(encoding="utf-8"))

print("top-level keys:", list(d.keys()))
def walk(o, pre="", depth=0):
    if depth > 2:
        return
    if isinstance(o, dict):
        for k, v in list(o.items())[:20]:
            if isinstance(v, dict):
                print(f"{pre}{k}:")
                walk(v, pre + "  ", depth + 1)
            elif isinstance(v, list):
                print(f"{pre}{k}: [list {len(v)}]")
            else:
                print(f"{pre}{k} = {v}")
walk(d)
