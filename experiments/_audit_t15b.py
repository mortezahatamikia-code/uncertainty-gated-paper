import json, os, glob

out = []

# 1) Does routing_validation_results.json contain plantdoc brier?
p = r'D:\Research\uncertainty-gated-paper\experiments\routing_calibration_validation\routing_validation_results.json'
j = json.load(open(p, encoding='utf-8'))
out.append("routing_validation keys: " + str(list(j.keys()))[:800])
txt = json.dumps(j)
out.append("contains 'brier': " + str('brier' in txt.lower()))

def find_key(node, key, path=""):
    hits = []
    if isinstance(node, dict):
        for k, v in node.items():
            if key in k.lower():
                hits.append(f"{path}.{k} = {v if not isinstance(v,(dict,list)) else type(v).__name__}")
            hits += find_key(v, key, path + "." + k)
    return hits

h = find_key(j, 'brier')
out.append("brier keys found: " + str(len(h)))
for x in h[:20]:
    out.append("  " + x)

# 2) controlled baselines
p = r'D:\Research\uncertainty-gated-paper\experiments\baseline_comparison\controlled_baseline_results.json'
j2 = json.load(open(p, encoding='utf-8'))
out.append("\n\n=== controlled_baseline_results.json ===")
out.append("keys: " + str(list(j2.keys()))[:900])
out.append(json.dumps(j2, indent=1)[:6000])

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_t15b.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
