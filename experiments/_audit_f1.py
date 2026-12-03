import json

j = json.load(open(r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json', encoding='utf-8'))
out = []
out.append("--- ablation_30ep ---")
for k, v in j['ablation_30ep'].items():
    if isinstance(v, dict) and isinstance(v.get('f1'), dict):
        out.append(f"{k:16s} acc {v['acc']['mean']:6.2f}+/-{v['acc']['std']:4.2f}  f1 {v['f1']['mean']:6.2f}+/-{v['f1']['std']:4.2f}")
    elif isinstance(v, dict) and 'component' in v:
        out.append(f"PEAK {v['component']} acc {v['acc']:.2f} f1 {v['f1']:.2f}")

out.append("")
out.append("--- feature_ablation ---")
for k, v in j['feature_ablation'].items():
    out.append(f"{k}: ind {v['inductive']['mean']:.2f}+/-{v['inductive']['std']:.2f}  trans {v['transductive']['mean']:.2f}+/-{v['transductive']['std']:.2f}")

out.append("")
out.append("--- feature_contributions ---")
for k, v in j['feature_contributions'].items():
    out.append(f"{k}: d={v['mean_diff_pp']:+.3f} p={v['p_t']:.3e}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_f1.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
