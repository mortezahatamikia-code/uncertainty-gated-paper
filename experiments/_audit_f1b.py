import json

out = []
P = r'D:\Research\uncertainty-gated-paper\experiments\paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json'
j = json.load(open(P, encoding='utf-8'))

# Where do PlantDoc brier numbers live in this file?
def find(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ('brier', 'brier_mean') and isinstance(v, (int, float)):
                if 0.2 < v < 0.32:
                    out.append(f"  {path}.{k} = {v}")
            find(v, path + "." + k)
    elif isinstance(node, list):
        pass

out.append("=== brier-like values in analysis_8view.json ===")
find(j)

# Also: per_class macro F1 and static_blend canonical f1
out.append("\n=== macro F1 checks ===")
out.append(f"per_class macro_f1 = {j['per_class']['macro_f1']*100:.2f}")
out.append(f"ablation_canonical static_blend f1 = {j['ablation_canonical']['static_blend']['f1']:.2f}")
out.append(f"ablation_canonical fisher896_ind f1 = {j['ablation_canonical']['fisher896_ind']['f1']:.2f}")
out.append(f"ablation_30ep static_blend f1 = {j['ablation_30ep']['static_blend']['f1']['mean']:.2f}")
out.append(f"ablation_30ep fisher896_ind f1 = {j['ablation_30ep']['fisher896_ind']['f1']['mean']:.2f}")

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_f1b.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
