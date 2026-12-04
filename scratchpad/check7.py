import json, pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")
a = json.loads((base / r"paper_rerun\results\augmented_full_2026-12-02\analysis_8view.json").read_text(encoding="utf-8"))

print("=== threshold_sweep (30-ep means) ===")
for tau, v in a["threshold_sweep"].items():
    def g(k, f="mean"):
        d = v.get(k)
        return d.get(f) if isinstance(d, dict) else None
    print(f"  tau={tau}: fast={g('fast_exit'):.4f}±{g('fast_exit','std'):.4f} | t1={g('tier1_acc'):.4f}±{g('tier1_acc','std'):.4f} | casc={g('cascade_acc'):.4f}±{g('cascade_acc','std'):.4f} | lat={g('latency'):.4f}±{g('latency','std'):.4f}")

print("\n=== hyper_sensitivity ===")
print(json.dumps(a["hyper_sensitivity"], indent=1)[:2500])
