import json, glob, os

R = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results'
Q = r'D:\Research\uncertainty-gated-paper\experiments\quantization_accuracy\results'
out = []

def dump(path, keys=None, depth=0):
    out.append(f"\n{'='*70}\n{os.path.basename(path)}\n{'='*70}")
    j = json.load(open(path, encoding='utf-8'))
    out.append(json.dumps(j, indent=1)[:12000])

for name in ['plantdoc_5way_50ep_2026-11-29.json',
             'plantdoc_official_2026-11-23.json',
             'plantdoc_consistent_2026-11-23.json']:
    p = os.path.join(R, name)
    if os.path.exists(p):
        dump(p)

for name in ['quantization_plantvillage_2026-11-17.json',
             'plantdoc_ladder_2026-11-17.json']:
    p = os.path.join(Q, name)
    if os.path.exists(p):
        dump(p)

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_sources.txt','w',encoding='utf-8').write("\n".join(out))
print("ok", len(out))
