import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments\paper_rerun\results")
for f in sorted(base.glob("*laplacianshot*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    print(f"\n{'='*70}\n{f.name}")
    def walk(obj, path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(obj, list):
            for i, v in enumerate(obj[:3]):
                walk(v, f"{path}[{i}]")
        else:
            if any(s in path.lower() for s in ("acc", "mean", "std", "peak", "regime", "summary")):
                print(f"  {path} = {obj}")
    walk(d)
