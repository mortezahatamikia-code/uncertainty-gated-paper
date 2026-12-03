import json

out = []

# ---- augmentation sensitivity (Table 19) ----
p = r'D:\Research\uncertainty-gated-paper\experiments\augmentation_sensitivity\results\augmentation_sensitivity.json'
j = json.load(open(p, encoding='utf-8'))
out.append("=== AUGMENTATION SENSITIVITY ===")
out.append(json.dumps(j, indent=1)[:9000])

# ---- controlled baselines (Tables 3/4/21) ----
p = r'D:\Research\uncertainty-gated-paper\experiments\baseline_comparison\controlled_baseline_results.json'
j = json.load(open(p, encoding='utf-8'))
out.append("\n\n=== CONTROLLED BASELINES keys ===")
out.append(str(list(j.keys()))[:2000])
out.append(json.dumps(j, indent=1)[:9000])

# ---- routing validation (Table 20 AURC etc.) ----
p = r'D:\Research\uncertainty-gated-paper\experiments\routing_calibration_validation\routing_validation_results.json'
j = json.load(open(p, encoding='utf-8'))
out.append("\n\n=== ROUTING VALIDATION ===")
out.append(str(list(j.keys()))[:1500])
out.append(json.dumps(j, indent=1)[:6000])

open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_other.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
