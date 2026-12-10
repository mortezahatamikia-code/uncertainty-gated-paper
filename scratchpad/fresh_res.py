import json, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
p = base / "experiments/quantization_accuracy/results/quantization_split_mahal_b070_fresh.json"
d = json.loads(p.read_text(encoding="utf-8"))
s = d["pd_official_5way_fresh"]

print("protocol:", d.get("protocol"), " runtime_s:", d.get("runtime_s"))
rows = [
    ("tier1_mahal_cal_b070", "Tier-1 calibrated"),
    ("split_ind_b070", "Split-inductive Fisher"),
    ("split_tr_b070", "Split-transductive"),
    ("casc_b070_t090_nohf", "Cascaded edge"),
]
print(f"\n{'config':<24}{'FP32':>8}{'INT8':>8}{'delta':>9}{'FNR fp32':>10}{'FNR int8':>10}")
for cfg, label in rows:
    f = s["fp32"]["summary"][cfg]
    i = s["int8"]["summary"][cfg]
    print(f"{label:<24}{f['acc']['mean']:8.2f}{i['acc']['mean']:8.2f}"
          f"{s['delta_int8_minus_fp32_pp'][cfg]['delta_acc_pp']:+9.2f}"
          f"{f['fnr']['mean']:10.2f}{i['fnr']['mean']:10.2f}")

# derived claims
fa = s["fp32"]["summary"]; ia = s["int8"]["summary"]
print("\ntransductive minus inductive:")
print(f"  FP32: {fa['split_tr_b070']['acc']['mean'] - fa['split_ind_b070']['acc']['mean']:+.2f} pp")
print(f"  INT8: {ia['split_tr_b070']['acc']['mean'] - ia['split_ind_b070']['acc']['mean']:+.2f} pp")
print("\ncascade drop:", f"{s['delta_int8_minus_fp32_pp']['casc_b070_t090_nohf']['delta_acc_pp']:+.2f} pp")
print("stage deltas range:",
      min(s["delta_int8_minus_fp32_pp"][c]["delta_acc_pp"] for c, _ in rows[:3]),
      "to",
      max(s["delta_int8_minus_fp32_pp"][c]["delta_acc_pp"] for c, _ in rows[:3]))
