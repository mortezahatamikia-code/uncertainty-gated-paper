import json
import numpy as np

P = r'D:\Research\uncertainty-gated-paper\experiments\augmentation_sensitivity\results\augmentation_sensitivity.json'
j = json.load(open(P, encoding='utf-8'))
out = []
out.append("conditions keys: " + str(list(j['conditions'].keys())))
out.append("")

for cond, d in j['conditions'].items():
    eps = d.get('per_episode')
    if not eps:
        out.append(f"{cond}: no per_episode; keys={list(d.keys())}")
        continue
    a = np.array([e['lw_alpha'] for e in eps])
    k = np.array([e['cov_cond'] for e in eps])
    ia = np.array([e['ind_acc_pct'] for e in eps])
    ta = np.array([e['tr_acc_pct'] for e in eps])
    n = eps[0]['n_support']
    out.append(
        f"{cond:18s} n={len(eps):3d} N={n:5d}  "
        f"rho={a.mean():.3f}+/-{a.std(ddof=0):.3f}  "
        f"kappa={k.mean():9.1f}  "
        f"ind={ia.mean():6.2f}+/-{ia.std(ddof=0):5.2f}  "
        f"trans={ta.mean():6.2f}+/-{ta.std(ddof=0):5.2f}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_aug.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
