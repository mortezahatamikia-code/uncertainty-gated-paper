import json, os, glob

ROOT = r'D:\Research\uncertainty-gated-paper'
out = []

out.append("=== files containing 97.41 / 97.36 / 96.12 ===")
for p in glob.glob(os.path.join(ROOT, 'experiments', '**', '*.json'), recursive=True):
    try:
        t = open(p, encoding='utf-8').read()
    except Exception:
        continue
    hits = [v for v in ('97.41', '97.36', '96.12', '98.49') if v in t]
    if hits:
        out.append(f"  {os.path.relpath(p, ROOT)}: {hits}")

out.append("")
out.append("=== controlled baseline: 11class + 5way summaries ===")
p = os.path.join(ROOT, 'experiments', 'baseline_comparison', 'controlled_baseline_results.json')
j = json.load(open(p, encoding='utf-8'))
for reg in ['regime_11class', 'regime_5way']:
    if reg not in j:
        continue
    s = j[reg].get('summary', {})
    out.append(f"[{reg}] keys={list(s.keys())}")
    for m, d in s.items():
        if isinstance(d, dict) and 'acc_mean' in d:
            out.append(f"   {m:22s} {d['acc_mean']:6.2f}+/-{d['acc_std']:5.2f}  f1 {d.get('f1_mean',0):6.2f}")

open(os.path.join(ROOT, 'experiments', 'AUDIT_97.txt'), 'w', encoding='utf-8').write("\n".join(out))
print("ok")
