import json, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_5way_50ep_2026-11-29.json").read_text(encoding="utf-8"))

for regime in ("fresh_w1", "fixed_w1"):
    s = d["plantdoc_5way"][regime]["summary"]
    b = s["static_blend"]; t1 = s["fisher_transductive"]
    print(f"\n=== {regime} : Static Blend vs Fisher Transductive ===")
    for metric, better in (("acc", "high"), ("f1", "high"), ("fnr", "low"), ("cross_species", "low"), ("mce", "low"), ("ece", "low")):
        vb, vt = b[metric]["mean"], t1[metric]["mean"]
        win = (vt > vb) if better == "high" else (vt < vb)
        mark = "OK " if win else "LOSS"
        print(f"  {metric:<14} blend={vb:7.3f}  trans={vt:7.3f}  -> {mark}")

print("\n=== AURC (PaperDoc table 15 uses aurc_maxp for blend, aurc_shannon??) ===")
b = d["plantdoc_5way"]["fresh_w1"]["summary"]["static_blend"]
t1 = d["plantdoc_5way"]["fresh_w1"]["summary"]["fisher_transductive"]
for k in ("aurc_maxp", "aurc_shannon"):
    print(f"  {k}: blend={b[k]['mean']:.3f}  trans={t1[k]['mean']:.3f}")
