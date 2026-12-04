import json, pathlib
p = pathlib.Path(r"E:\work\research-few-shot\experiments\paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json")
d = json.loads(p.read_text(encoding="utf-8"))
def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        if obj and not isinstance(obj[0], (dict, list)):
            print(f"{path} = {obj}")
        else:
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")
    else:
        print(f"{path} = {obj}")
walk(d)
