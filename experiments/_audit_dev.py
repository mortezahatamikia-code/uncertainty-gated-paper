import json, os
p = r'D:\Research\uncertainty-gated-paper\experiments\edge_device_benchmark\results\benchmark_report.json'
j = json.load(open(p, encoding='utf-8'))
out = [json.dumps(j, indent=1)]
open(r'D:\Research\uncertainty-gated-paper\experiments\AUDIT_device.txt', 'w', encoding='utf-8').write("\n".join(out))
print("ok")
