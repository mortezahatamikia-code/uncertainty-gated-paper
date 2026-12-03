import json, os

R = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results'
Q = r'D:\Research\uncertainty-gated-paper\experiments\quantization_accuracy\results'
out = []


def g(d, *keys, default=None):
    cur = d
    for k in keys:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


# ---------- PlantDoc 5-way 50 episodes ----------
p = os.path.join(R, 'plantdoc_5way_50ep_2026-11-29.json')
j = json.load(open(p, encoding='utf-8'))
out.append("PLANTDOC 5-WAY 50EP  (plantdoc_5way_50ep_2026-11-29.json)")
for scen in ['fixed_w1', 'fixed_w2', 'fresh_w1', 'fresh_w2']:
    s = g(j, 'plantdoc_5way', scen, 'summary')
    if not s:
        continue
    out.append(f"\n  [{scen}]")
    for m in ['static_blend', 'fisher_inductive', 'fisher_transductive', 'cascaded_edge']:
        if m not in s:
            continue
        a = s[m].get('acc', {})
        f = s[m].get('f1', {})
        fn = s[m].get('fnr', {})
        cs = s[m].get('cross_species', {})
        ec = s[m].get('ece', {})
        mc = s[m].get('mce', {})
        br = s[m].get('brier', {})
        fe = s[m].get('fast_exit_pct', {})
        out.append(
            f"    {m:20s} acc {a.get('mean',0):6.2f}+/-{a.get('std',0):5.2f} "
            f"f1 {f.get('mean',0):6.2f} fnr {fn.get('mean',0):5.2f} "
            f"cross {cs.get('mean',0):5.2f} ece {ec.get('mean',0):6.2f} "
            f"mce {mc.get('mean',0):6.2f} brier {br.get('mean',0):.3f} "
            f"fast {fe.get('mean',0):5.2f}")
    pa = g(j, 'plantdoc_5way', scen, 'paired') or {}
    for k, v in pa.items():
        out.append(f"    PAIRED {k}: d={v.get('mean_diff_pp',0):+.2f}pp p={v.get('paired_p',1):.4g} "
                   f"W/L/T={v.get('wins_b')}/{v.get('losses_b')}/{v.get('ties')} wilcox_p={v.get('wilcoxon_p',1):.4g}")

# ---------- PlantDoc official ----------
p = os.path.join(R, 'plantdoc_official_2026-11-23.json')
if os.path.exists(p):
    j = json.load(open(p, encoding='utf-8'))
    out.append("\n\nPLANTDOC OFFICIAL (plantdoc_official_2026-11-23.json)")
    out.append(json.dumps(j, indent=1)[:4000])

# ---------- PlantDoc consistent ----------
p = os.path.join(R, 'plantdoc_consistent_2026-11-23.json')
if os.path.exists(p):
    j = json.load(open(p, encoding='utf-8'))
    out.append("\n\nPLANTDOC CONSISTENT (plantdoc_consistent_2026-11-23.json)")
    out.append(json.dumps(j, indent=1)[:6000])

# ---------- 27-way 30-seed + cropguided ----------
for root in (R,):
    for name in os.listdir(root):
        if '27way_30seed' in name and name.endswith('.json'):
            j = json.load(open(os.path.join(root, name), encoding='utf-8'))
            out.append(f"\n\n27-WAY 30-SEED ({name})")
            pd30 = g(j, 'plantdoc_27way_30seed') or j
            # print method table
            out.append(json.dumps(pd30, indent=1)[:9000])

# ---------- quantization PlantVillage ----------
p = os.path.join(Q, 'quantization_plantvillage_2026-11-17.json')
j = json.load(open(p, encoding='utf-8'))
out.append("\n\nQUANTIZATION PLANTVILLAGE")
for prec in ['fp32', 'int8']:
    d = g(j, 'plantvillage', prec) or {}
    out.append(f"  {prec}")
    for stage in ['tier1', 'bioclip_only', 'fisher', 'cascaded', 'transductive']:
        if stage in d and isinstance(d[stage], dict):
            out.append(f"    {stage:12s} acc {d[stage]['accuracy']:7.2f} f1 {d[stage]['macro_f1']:7.2f} fnr {d[stage].get('fnr',0):5.2f}")
    out.append(f"    fast_exit_pct {d.get('fast_exit_pct')}")

# ---------- plantdoc ladder (27-way single split) ----------
p = os.path.join(Q, 'plantdoc_ladder_2026-11-17.json')
j = json.load(open(p, encoding='utf-8'))
out.append("\n\nPLANTDOC LADDER (27-way single split)")
out.append(json.dumps(j, indent=1))

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_sources2.txt', 'w', encoding='utf-8').write("\n".join(out))
print("written")
