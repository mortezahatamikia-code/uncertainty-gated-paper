import json, sys

P = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json'
j = json.load(open(P))

lines = []
lines.append("=== SUMMARY (30 episodes, 8-view) ===")
for k in ['tier1', 'dino_only', 'bio_only', 'text_only', 'static_blend',
          'fisher896_ind', 'fisher896_tr', 'fisher512_ind', 'fisher512_tr',
          'fisher384_ind', 'fisher384_tr', 'cascaded_ind', 'cascaded_tr']:
    a = j['summary'][k]['acc']
    f = j['summary'][k]['f1']
    lines.append(f"{k:16s} acc {a['mean']:7.2f} +/- {a['std']:5.2f}   f1 {f['mean']:7.2f} +/- {f['std']:5.2f}")

lines.append("")
lines.append("=== FNR ===")
for k in ['fisher896_tr', 'cascaded_tr']:
    if 'fnr' in j['summary'][k]:
        v = j['summary'][k]['fnr']
        lines.append(f"{k:16s} fnr {v['mean']:6.3f} +/- {v['std']:5.3f}")

lines.append("")
lines.append("=== LATENCY ===")
lat = j['latency']
lines.append(f"fast_exit  {lat['fast_exit_pct']['mean']:7.2f} +/- {lat['fast_exit_pct']['std']:5.2f}")
lines.append(f"weighted   {lat['weighted_latency_ms']['mean']:7.2f} +/- {lat['weighted_latency_ms']['std']:5.2f} ms")
lines.append(f"fps        {lat['fps']['mean']:7.2f} +/- {lat['fps']['std']:5.2f}")
lines.append(f"casc acc   {lat['cascade_acc']['mean']:7.2f} +/- {lat['cascade_acc']['std']:5.2f}")
lines.append(f"casc fnr   {lat['cascade_fnr']['mean']:7.2f} +/- {lat['cascade_fnr']['std']:5.2f}")

lines.append("")
lines.append("=== ABLATION CANONICAL (single run) ===")
for k, v in j['ablation_canonical'].items():
    if isinstance(v, dict) and 'acc' in v and isinstance(v['acc'], (int, float)):
        lines.append(f"{k:16s} acc {v['acc']:6.2f}  f1 {v['f1']:6.2f}")

lines.append("")
lines.append("=== ABLATION 30ep ===")
for k, v in j['ablation_30ep'].items():
    if isinstance(v, dict) and 'acc' in v and isinstance(v['acc'], dict):
        lines.append(f"{k:16s} acc {v['acc']['mean']:6.2f} +/- {v['acc']['std']:4.2f}  f1 {v['f1']['mean']:6.2f}")
    elif isinstance(v, dict) and 'component' in v:
        lines.append(f"PEAK EPISODE   component={v['component']} acc {v['acc']:.2f} f1 {v['f1']:.2f}")

lines.append("")
lines.append("=== FEATURE ABLATION ===")
for k, v in j['feature_ablation'].items():
    lines.append(f"{k:4s} ind {v['inductive']['mean']:6.2f} +/- {v['inductive']['std']:4.2f}   trans {v['transductive']['mean']:6.2f} +/- {v['transductive']['std']:4.2f}")

lines.append("")
lines.append("=== SIGNIFICANCE ===")
for k, v in j['significance'].items():
    if 'p_t' in v:
        lines.append(f"{k}: d={v['mean_diff_pp']:+.3f}pp t={v['paired_t']:.3f} p={v['p_t']:.3e} "
                     f"wilcox_p={v['p_wilcoxon']:.3e} W/L/T={v['wins']}/{v['losses']}/{v['ties']} dz={v['cohens_dz']:.3f}")
    else:
        lines.append(f"{k}: discordant={v['discordant']} p={v['p_exact_binomial']:.3e} "
                     f"chi2={v['chi2_uncorrected']:.2f} chi2e={v['chi2_edwards']:.2f} "
                     f"(a_right_b_wrong={v['a_right_b_wrong']}, a_wrong_b_right={v['a_wrong_b_right']})")

lines.append("")
lines.append("=== CALIBRATION ===")
c = j['calibration']
lines.append(f"tier1_raw    ece {c['tier1_raw']['ece']['ece_pct']:.2f}  mce {c['tier1_raw']['ece']['mce_pct']:.2f}  brier {c['tier1_raw']['brier']:.4f}  aurc {c['tier1_raw']['aurc_maxprob']:.2f}")
lines.append(f"tier1_temp   T {c['tier1_temp']['T']:.4f}  ece_full {c['tier1_temp']['ece_full']['ece_pct']:.2f}  mce_full {c['tier1_temp']['ece_full']['mce_pct']:.2f}  brier_full {c['tier1_temp']['brier_full']:.4f}")
lines.append(f"             ece_held {c['tier1_temp']['ece_heldout']['ece_pct']:.2f}  mce_held {c['tier1_temp']['ece_heldout']['mce_pct']:.2f}  brier_held {c['tier1_temp']['brier_heldout']:.4f}")
sg = c['shannon_gate']
lines.append(f"shannon_gate aurc {sg['aurc']:.2f}  cov {sg['coverage_pct']:.2f}  acc {sg['accepted_acc_pct']}  risk {sg['selective_risk_pct']}")
lines.append(f"tier2_ind    ece {c['tier2_inductive']['ece']['ece_pct']:.2f}  mce {c['tier2_inductive']['ece']['mce_pct']:.2f}  brier {c['tier2_inductive']['brier']:.4f}")
lines.append(f"tier2_trans  ece {c['tier2_transductive']['ece']['ece_pct']:.2f}  mce {c['tier2_transductive']['ece']['mce_pct']:.2f}  brier {c['tier2_transductive']['brier']:.4f}  aurc {c['tier2_transductive']['aurc']:.2f}")
t50 = c['tier2_transductive_T050']
lines.append(f"tier2_T050   ece_full {t50['ece_full']['ece_pct']:.3f}  mce_full {t50['ece_full']['mce_pct']:.2f}  brier_full {t50['brier_full']:.4f}")
lines.append(f"             ece_held {t50['ece_heldout']['ece_pct']:.3f}  mce_held {t50['ece_heldout']['mce_pct']:.2f}  brier_held {t50['brier_heldout']:.4f}")

lines.append("")
lines.append("=== THRESHOLD SWEEP (30 ep mean) ===")
for t, v in sorted(j['threshold_sweep'].items(), key=lambda kv: float(kv[0])):
    fe = v['fast_exit']; t1 = v.get('tier1_acc'); ca = v['cascade_acc']; la = v['latency']
    t1s = f"{t1['mean']:6.2f}+/-{t1['std']:4.2f}" if t1 else "   --  "
    lines.append(f"tau={t}  fast {fe['mean']:6.2f}+/-{fe['std']:4.2f}  t1 {t1s}  casc {ca['mean']:6.2f}+/-{ca['std']:4.2f}  lat {la['mean']:7.2f}+/-{la['std']:5.2f}")

lines.append("")
lines.append("=== TIER ROUTING (tau=0.35) ===")
for k, v in j['tier_routing'].items():
    lines.append(f"{k:16s} {v['mean']:7.2f} +/- {v['std']:5.2f}")

lines.append("")
lines.append("=== HYPER SENSITIVITY ===")
for grp, vals in j['hyper_sensitivity'].items():
    for k, v in vals.items():
        lines.append(f"{grp:18s} {k:5s} {v['mean']:6.2f} +/- {v['std']:4.2f}")

lines.append("")
lines.append("=== TAU SENSITIVITY (canonical) ===")
for t, v in sorted(j['tau_sensitivity'].items(), key=lambda kv: float(kv[0])):
    lines.append(f"tau={t} fast {v['fast_exit']:6.2f} t1 {v['tier1_acc']} casc {v['cascade_acc']:6.2f}")

lines.append("")
lines.append("=== PER CLASS (canonical) ===")
pc = j['per_class']
lines.append(f"acc {pc['accuracy']:.4f}  macroP {pc['macro_precision']:.4f}  macroR {pc['macro_recall']:.4f}  macroF1 {pc['macro_f1']:.4f}  cross {pc['cross_species_pct']:.4f}")
for i, cname in enumerate(pc['classes']):
    lines.append(f"  {cname:22s} P {pc['precision'][i]:.3f} R {pc['recall'][i]:.3f} F1 {pc['f1'][i]:.3f} n {pc['support'][i]}")

lines.append("")
lines.append("=== RISK COVERAGE AURC ===")
for k, v in j['risk_coverage'].items():
    lines.append(f"{k:16s} aurc {v['aurc_pct']:.2f}  final_acc {v['final_acc_pct']:.2f}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_ground_truth.txt', 'w', encoding='utf-8').write("\n".join(lines))
print("written")
