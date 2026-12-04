import json, pathlib, re

root = pathlib.Path(r"E:\work\research-few-shot")
new = json.loads((root / "experiments/augmentation_sensitivity/results/augmentation_sensitivity_2026-12-04.json").read_text(encoding="utf-8"))
tex = (root / "paper/sections/05_results.tex").read_text(encoding="utf-8")

# build expected row values from the artifact
def mean(cond, col): return new["conditions"][cond]["aggregate"][col + "_mean"]
def std(cond, col): return new["conditions"][cond]["aggregate"][col + "_std"]

checks = [
    ("$v=1$",  "views1",      "57", "0.573", "574"),
    ("$v=2$",  "views2",      "59", "0.580", "586"),
    ("$v=4$",  "views4",      "88", "0.420", "880"),
    ("$v=8$",  "views8",      "14", "0.258", "1.4"),
    ("Geometric only",  "geo8",   "16", "0.229", "1.6"),
    ("Photometric only","photo8", "55", "0.104", "5.5"),
    ("Replicate-8",     "replicate8", "96", "0.072", "9.6"),
]
print("verifying table rows against the NEW artifact\n")
ok = True
for label, cond, cond_pat, alpha_exp, kappa_exp in checks:
    m = mean(cond, "ind_acc_pct"); s = std(cond, "ind_acc_pct")
    t = mean(cond, "tr_acc_pct"); ts = std(cond, "tr_acc_pct")
    a = mean(cond, "lw_alpha"); k = mean(cond, "cov_cond")
    row = f"{m:.2f}$\\pm${s:.2f} & {t:.2f}$\\pm${ts:.2f}"
    found = row in tex
    alpha_ok = f"{a:.3f}" == alpha_exp
    kappa_ok = kappa_exp in f"{k:.3g}"
    status = "OK" if (found and alpha_ok and kappa_ok) else "MISMATCH"
    if status != "OK": ok = False
    print(f"  {label:18s} ind/tr={row:24s} rho*={a:.3f} kappa={k:.0f}  -> {status}")
    if not found: print(f"      row NOT found in tex")

# full pipeline = first 10 episodes of views8
eps = new["conditions"]["views8"]["per_episode"][:10]
import statistics as st
fi = st.mean([e["ind_acc_pct"] for e in eps]); fis = st.pstdev([e["ind_acc_pct"] for e in eps])
ft = st.mean([e["tr_acc_pct"] for e in eps]);  fts = st.pstdev([e["tr_acc_pct"] for e in eps])
fa = st.mean([e["lw_alpha"] for e in eps]);    fas = st.pstdev([e["lw_alpha"] for e in eps])
row = f"{fi:.2f}$\\pm${fis:.2f} & {ft:.2f}$\\pm${fts:.2f}"
found = row in tex
print(f"  {'Full pipeline':18s} ind/tr={row:24s} rho*={fa:.3f}  -> {'OK' if found else 'MISMATCH'}")

print("\nALL ROWS MATCH:", ok and found)
