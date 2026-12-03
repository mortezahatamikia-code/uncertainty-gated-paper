import json

P = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\plantdoc_27way_30seed_and_cropguided_2026-11-30.json'
j = json.load(open(P, encoding='utf-8'))
out = []
root = j['plantdoc_27way_30seed']
out.append("27-way keys: " + ", ".join(root.keys()))

s = root.get('summary') or root.get('summary_252') or root
if 'static_blend' in json.dumps(s)[:2000] or isinstance(s, dict):
    pass

# find the method->metrics dict
def try_summary(node):
    if isinstance(node, dict) and 'static_blend' in node:
        return node
    if isinstance(node, dict):
        for v in node.values():
            r = try_summary(v)
            if r:
                return r
    return None

summ = try_summary(root)
if summ:
    for m, d in summ.items():
        if not isinstance(d, dict):
            continue
        line = f"{m:22s}"
        for k in ['acc', 'f1', 'fnr', 'cross_species', 'ece', 'mce', 'brier']:
            if k in d and isinstance(d[k], dict):
                line += f"  {k}={d[k]['mean']:.3f}+/-{d[k]['std']:.3f}"
        out.append(line)

out.append("")
out.append("=== RAW 27way block (truncated) ===")
out.append(json.dumps(root, indent=1)[:8000])

out.append("")
out.append("=== EQUAL COVERAGE ===")
out.append(json.dumps(j.get('plantvillage_equal_coverage', {}), indent=1)[:3000])

out.append("")
out.append("=== INT8 HIER MOE ===")
out.append(json.dumps(j.get('plantdoc_int8_8view_hierarchical_moe', {}), indent=1)[:4000])

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_27way.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
