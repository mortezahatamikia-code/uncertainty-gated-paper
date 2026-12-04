import json, pathlib, numpy as np

base = pathlib.Path(r"E:\work\research-few-shot")
a = json.loads((base / "experiments/paper_rerun/results/augmented_full_2026-12-02/analysis_8view.json").read_text(encoding="utf-8"))
dev = json.loads((base / "experiments/edge_device_benchmark/results/benchmark_report.json").read_text(encoding="utf-8"))

print("=== device benchmark: which machine? ===")
print(json.dumps(dev["device"], indent=1))

print("\n=== on-device measured constants ===")
lat = dev["latency"]
t1 = lat["tier1"]["total_ms"]["mean"]
t2_inc = lat["tier2"]["incremental_ms"]["mean"]
print(f"  Tier-1 total       = {t1:.2f} ms")
print(f"  Tier-2 incremental = {t2_inc:.2f} ms")
print(f"  Tier-2 full        = {t1 + t2_inc:.2f} ms")
print(f"  cascade e2e (meas) = {lat['cascade_end_to_end_ms']['mean']:.2f} ms")
print(f"  fast_exit_fraction = {lat['fast_exit_fraction']:.4f}")

print("\n=== reconstructions ===")
print(f"  Using device fast-exit 18.00%: {0.18*t1 + 0.82*(t1+t2_inc):.2f} ms  (measured {lat['cascade_end_to_end_ms']['mean']:.2f})")
fe = a["summary"]["fast_exit"]["mean"]/100.0
print(f"  Using 30-ep fast-exit {fe*100:.3f}%: {fe*t1 + (1-fe)*(t1+t2_inc):.2f} ms   <- paper's 152.01?")
print(f"  analysis_8view latency mean = {a['tier_routing']['latency']['mean']:.4f} ms, std={a['tier_routing']['latency']['std']:.4f}")

print("\n=== any ASUS / TUF / FX506 mention anywhere in the repo? ===")
hits = []
for p in base.rglob("*"):
    if not p.is_file():
        continue
    s = str(p).replace("\\", "/")
    if any(x in s for x in ("/.git/", "/node_modules/", "/.venv/", "/build/")):
        continue
    if p.suffix.lower() not in (".py", ".json", ".md", ".tex", ".txt", ".ps1", ".kt"):
        continue
    try:
        t = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for kw in ("ASUS", "TUF", "FX506", "fx506"):
        if kw in t:
            hits.append((str(p.relative_to(base)), kw))
print(hits if hits else "  NONE — no ASUS reference in the project")
