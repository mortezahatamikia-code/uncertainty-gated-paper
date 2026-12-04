import json, pathlib, statistics as st

base = pathlib.Path(r"E:\work\research-few-shot\experiments")

cb = json.loads((base / "baseline_comparison" / "controlled_baseline_results.json").read_text(encoding="utf-8"))
fb = json.loads((base / "paper_rerun" / "results" / "fair_baselines_2026-11-18.json").read_text(encoding="utf-8"))
aug = json.loads((base / "augmentation_sensitivity" / "results" / "augmentation_sensitivity.json").read_text(encoding="utf-8"))
full = json.loads((base / "paper_rerun" / "results" / "augmented_full_2026-12-02" / "summary.json").read_text(encoding="utf-8"))

def per_ep(container, key):
    return [e[key]["acc"] for e in container["per_episode"]]

cb11 = cb["regime_11class"]["per_episode_dump"] if "per_episode_dump" in cb["regime_11class"] else None
print("controlled regime_11class keys:", list(cb["regime_11class"].keys()))

# compare per-episode arrays if both expose them
fb_eps = fb["regime_11class_5shot"]["per_episode"]
fb_ind = [e["biodino_inductive"]["acc"] for e in fb_eps]
fb_tr  = [e["biodino_transductive"]["acc"] for e in fb_eps]

print("\n=== fair_baselines per-episode (30) ===")
print(" inductive  mean=%.6f std_pop=%.6f std_samp=%.6f" % (st.mean(fb_ind), st.pstdev(fb_ind), st.stdev(fb_ind)))
print(" transductive mean=%.6f std_pop=%.6f std_samp=%.6f" % (st.mean(fb_tr), st.pstdev(fb_tr), st.stdev(fb_tr)))

# compare vs the augmentation v=1 condition (single-view, same seed rule, N=55)
v1 = aug["conditions"]["views1"]
v1_ind = [e["ind_acc_pct"] for e in v1]
v1_tr  = [e["tr_acc_pct"] for e in v1]
print("\n=== augmentation views1 (single-view, 30 ep) ===")
print(" inductive  mean=%.6f std_pop=%.6f" % (st.mean(v1_ind), st.pstdev(v1_ind)))
print(" transductive mean=%.6f std_pop=%.6f" % (st.mean(v1_tr), st.pstdev(v1_tr)))

# episode-by-episode delta between fair_baselines and augmentation v1
print("\n=== episode-wise comparison fair_baselines[ind] vs aug[v=1][ind] ===")
diffs = [a-b for a,b in zip(fb_ind, v1_ind)]
print(" identical episodes:", sum(1 for d in diffs if abs(d) < 1e-9), "/", len(diffs))
print(" max |delta|: %.9f" % max(abs(d) for d in diffs))

print("\n=== episode-wise: fair_baselines[tr] vs aug[v=1][tr] ===")
d2 = [a-b for a,b in zip(fb_tr, v1_tr)]
print(" identical episodes:", sum(1 for d in d2 if abs(d) < 1e-9), "/", len(d2))
print(" max |delta|: %.9f" % max(abs(d) for d in d2))
