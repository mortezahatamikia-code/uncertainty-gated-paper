import json, os, glob

out = []

# Search ALL json under experiments for brier-ish values matching paper Table 15
targets = [0.288, 0.257, 0.262, 0.229]
out.append("=== SEARCH for PlantDoc Brier 0.288/0.257/0.262/0.229 ===")
for p in glob.glob(r'D:\Research\uncertainty-gated-paper\experiments\**\*.json', recursive=True):
    try:
        txt = open(p, encoding='utf-8').read()
    except Exception:
        continue
    hits = [t for t in targets if str(t) in txt]
    if hits:
        out.append(f"  {os.path.relpath(p, r'D:\Research\uncertainty-gated-paper')}: {hits}")

# std values for plantdoc 5way fresh scenarios
P = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\plantdoc_5way_50ep_2026-11-29.json'
j = json.load(open(P, encoding='utf-8'))
out.append("\n\n=== fresh_w1 / fresh_w2 with std ===")
for scen in ['fresh_w1', 'fresh_w2']:
    s = j['plantdoc_5way'][scen]['summary']
    out.append(f"[{scen}]")
    for m in ['static_blend', 'fisher_transductive', 'cascaded_edge']:
        d = s[m]
        out.append(f"  {m:20s} ece {d['ece']['mean']:.2f}+/-{d['ece']['std']:.2f}  "
                   f"mce {d['mce']['mean']:.2f}+/-{d['mce']['std']:.2f}  "
                   f"aurc_maxp {d['aurc_maxp']['mean']:.2f}+/-{d['aurc_maxp']['std']:.2f}  "
                   f"aurc_shannon {d['aurc_shannon']['mean']:.2f}+/-{d['aurc_shannon']['std']:.2f}  "
                   f"fnr {d['fnr']['mean']:.2f}+/-{d['fnr']['std']:.2f}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_brier.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
