import json, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_5way_50ep_2026-11-29.json").read_text(encoding="utf-8"))

for regime in ("fresh_w1", "fixed_w1", "fresh_w2", "fixed_w2"):
    r = d["plantdoc_5way"][regime]
    print(f"\n{'='*70}\n{regime}  (n_episodes={r['n_episodes']})")
    for m, s in r["summary"].items():
        print(f"  {m}: " + json.dumps(s))
    print(f"  --- paired ---")
    for k, v in r["paired"].items():
        print(f"  {k}: " + json.dumps(v))
