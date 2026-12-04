import json, pathlib, statistics as st

base = pathlib.Path(r"E:\work\research-few-shot\experiments")
cb = json.loads((base / "baseline_comparison" / "controlled_baseline_results.json").read_text(encoding="utf-8"))
fb = json.loads((base / "paper_rerun" / "results" / "fair_baselines_2026-11-18.json").read_text(encoding="utf-8"))
aug = json.loads((base / "augmentation_sensitivity" / "results" / "augmentation_sensitivity.json").read_text(encoding="utf-8"))

cb_eps = cb["regime_11class"]["per_episode"]
print("controlled per-episode entry keys:", list(cb_eps[0].keys())[:12])

fb_eps = fb["regime_11class_5shot"]["per_episode"]
fb_ind = [e["biodino_inductive"]["acc"] for e in fb_eps]
fb_tr  = [e["biodino_transductive"]["acc"] for e in fb_eps]

# controlled: try to find the biodino series
def get_series(container, name):
    for k in (name, name + "_acc", "acc"):
        try:
            return [e[k] for e in container]
        except Exception:
            continue
    return None

# print one raw entry
print("sample controlled ep[0]:", json.dumps(cb_eps[0])[:400])
print("\nsample fair ep[0]:", json.dumps(fb_eps[0])[:400])

v1raw = aug["conditions"]["views1"]
print("\nviews1 type:", type(v1raw), list(v1raw.keys())[:6] if isinstance(v1raw, dict) else "")
