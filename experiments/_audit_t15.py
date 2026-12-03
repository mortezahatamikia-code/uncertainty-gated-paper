import json, re, os

# Check the PlantDoc 5-way rows in Table 15 (tab:calibration_metrics)
P = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\plantdoc_5way_50ep_2026-11-29.json'
j = json.load(open(P, encoding='utf-8'))
out = []
out.append("=== Table 15 PlantDoc rows: which scenario reproduces the paper? ===")
for scen in ['fixed_w1', 'fixed_w2', 'fresh_w1', 'fresh_w2']:
    s = j['plantdoc_5way'][scen]['summary']
    out.append(f"\n[{scen}]")
    for m in ['static_blend', 'fisher_inductive', 'fisher_transductive', 'cascaded_edge']:
        d = s[m]
        out.append(f"  {m:20s} ece {d['ece']['mean']:6.2f}  mce {d['mce']['mean']:6.2f}  "
                   f"aurc_maxp {d['aurc_maxp']['mean']:5.2f}  fnr {d['fnr']['mean']:5.2f}")

out.append("\n\nPAPER Table 15 PlantDoc rows:")
out.append("  Cascaded Edge (w=1, deployed)     ECE 10.13+-5.66  MCE 35.12+-19.92  AURC 7.37+-7.35  FNR 1.71+-3.11")
out.append("  Fisher + LW Transductive (w=1)    ECE 10.65+-4.30  MCE 27.96+-18.22  AURC 7.78+-8.61  FNR 1.55+-2.73")
out.append("  Fisher + LW Transductive (w=2)    ECE 10.61+-4.41  MCE 25.83+-17.89  AURC 7.89+-8.68  FNR 1.55+-2.73")
out.append("  Static Multi-Backbone Blend       ECE 11.11+-3.96  MCE 38.32+-13.43  AURC 5.41+-6.37  FNR 1.55+-2.92")

# Brier
out.append("\n\nBrier keys present?")
for scen in ['fixed_w1', 'fresh_w1', 'fresh_w2']:
    d = j['plantdoc_5way'][scen]['summary']['static_blend']
    out.append(f"  {scen}: keys={sorted(d.keys())}")
    if 'brier' in d:
        out.append(f"     brier mean={d['brier']['mean']:.4f}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_t15.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
