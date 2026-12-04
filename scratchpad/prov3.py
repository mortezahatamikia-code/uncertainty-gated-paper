import json, pathlib, statistics as st

base = pathlib.Path(r"E:\work\research-few-shot\experiments")
cb = json.loads((base / "baseline_comparison" / "controlled_baseline_results.json").read_text(encoding="utf-8"))
fb = json.loads((base / "paper_rerun" / "results" / "fair_baselines_2026-11-18.json").read_text(encoding="utf-8"))
aug = json.loads((base / "augmentation_sensitivity" / "results" / "augmentation_sensitivity.json").read_text(encoding="utf-8"))

cb_eps = cb["regime_11class"]["per_episode"]
cb_ind = [e["biodino_inductive"]["acc"] for e in cb_eps]
cb_tr  = [e["biodino_transductive"]["acc"] for e in cb_eps]

fb_eps = fb["regime_11class_5shot"]["per_episode"]
fb_ind = [e["biodino_inductive"]["acc"] for e in fb_eps]
fb_tr  = [e["biodino_transductive"]["acc"] for e in fb_eps]

aug_eps = aug["conditions"]["views1"]["per_episode"]
au_ind = [e["ind_acc_pct"] for e in aug_eps]
au_tr  = [e["tr_acc_pct"] for e in aug_eps]

def rep(label, a):
    print(f"  {label:34s} n={len(a):3d} mean={st.mean(a):.6f} pop={st.pstdev(a):.6f} samp={st.stdev(a):.6f} peak={max(a):.4f}")

print("=== inductive ===")
rep("controlled_baseline", cb_ind); rep("fair_baselines", fb_ind); rep("augmentation v=1", au_ind)
print("\n=== transductive ===")
rep("controlled_baseline", cb_tr); rep("fair_baselines", fb_tr); rep("augmentation v=1", au_tr)

def cmp(n1, a, n2, b):
    same = sum(1 for x,y in zip(a,b) if abs(x-y) < 1e-9)
    print(f"  {n1} vs {n2}: identical={same}/{min(len(a),len(b))}  max|d|={max(abs(x-y) for x,y in zip(a,b)):.9f}")

print("\n=== episode-wise identity ===")
cmp("controlled[tr]", cb_tr, "fair[tr]", fb_tr)
cmp("controlled[tr]", cb_tr, "aug[v1][tr]", au_tr)
cmp("fair[tr]", fb_tr, "aug[v1][tr]", au_tr)
cmp("controlled[ind]", cb_ind, "fair[ind]", fb_ind)
cmp("controlled[ind]", cb_ind, "aug[v1][ind]", au_ind)
cmp("fair[ind]", fb_ind, "aug[v1][ind]", au_ind)
