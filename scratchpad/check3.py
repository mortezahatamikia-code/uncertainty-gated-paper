import json, pathlib, statistics as st
base = pathlib.Path(r"E:\work\research-few-shot\experiments")

aug = json.loads((base / r"augmentation_sensitivity\results\augmentation_sensitivity.json").read_text(encoding="utf-8"))
print("=== augmentation_sensitivity: computed means per condition ===")
for cond, obj in aug["conditions"].items():
    eps = obj["per_episode"] if isinstance(obj, dict) and "per_episode" in obj else obj
    if not isinstance(eps, list):
        continue
    n = len(eps)
    def m(k):
        vals = [e[k] for e in eps if k in e]
        return (st.mean(vals), st.pstdev(vals), len(vals)) if vals else (None, None, 0)
    alpha = m("lw_alpha"); ind = m("ind_acc_pct"); tr = m("tr_acc_pct"); cond_n = m("cov_cond")
    print(f"  {cond:14s} n={n:3d}  lw={alpha[0]:.4f}±{alpha[1]:.4f}  kappa={cond_n[0]:.1f}  ind={ind[0]:.2f}±{ind[1]:.2f}  tr={tr[0]:.2f}±{tr[1]:.2f}")

cal = json.loads((base / r"paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json").read_text(encoding="utf-8"))
c = cal["calibration"]
print("\n=== calibration scalars ===")
def show(name, d):
    def g(*ks):
        x = d
        for k in ks:
            if not isinstance(x, dict): return None
            x = x.get(k)
        return x
    print(f"  {name}: ece={g('ece','ece_pct')} mce={g('ece','mce_pct')} brier={g('brier')} aurc={g('aurc')}")
show("tier1_raw", c["tier1_raw"])
show("tier2_inductive", c["tier2_inductive"])
for key in c:
    if "refined" in key or "tier2_tr" in key or "temp" in key:
        print(f"  [{key}] {json.dumps({k: v for k, v in c[key].items() if not isinstance(v, dict)})}")
        for sub in ("ece", "ece_full", "ece_heldout"):
            if sub in c[key]:
                print(f"     {sub}: ece={c[key][sub].get('ece_pct')} mce={c[key][sub].get('mce_pct')}")
