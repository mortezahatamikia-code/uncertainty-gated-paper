import pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
txt = (base / "scratchpad/paper.txt").read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")

# determine printed footer number per physical page
def footer(p):
    lines = [l.strip() for l in p.split("\n") if l.strip()]
    if not lines:
        return None
    last = lines[-1]
    m = re.fullmatch(r"(\d{1,3})", last)
    return int(m.group(1)) if m else None

print("=== physical page -> printed footer ===")
for i, p in enumerate(pages):
    if i < 8:
        print(f"  physical {i+1:2d} -> printed {footer(p)}")

probes = [
    ("Highlights", "Highlights"),
    ("Abstract", "Deploying few-shot plant disease diagnosis"),
    ("Eq.3 / constrained objective", "agronomic safety"),
    ("Real-Time Stream Latency bullet", "Real-Time Stream Latency"),
    ("Notation: L_max", "Real-time stream-level average latency budget"),
    ("Notation: M_max", "Mobile resident memory budget"),
    ("Sec 4.4.3 transductive", "Closed-Form Transductive"),
    ("PlantDoc 27-way 30-seed", "27-way 5-shot stress test across 30"),
    ("Equal-coverage analysis", "Equal-coverage analysis"),
    ("Crop-guided analysis", "Crop-guided analysis"),
    ("Hyperparameter note (71.4)", "verified support dominance"),
    ("Sec 7.1 Operational Edge", "Operational Edge Deployment"),
    ("Sec 7.2 pseudo-replication", "Statistical pseudo-replication"),
    ("Table 3 comparative", "Controlled comparison with few-shot baseline paradigms"),
    ("Table 5 batchsize", "sequential and buffered query streaming"),
    ("Table 8 paired test", "Paired statistical evaluation"),
    ("Table 12 device_perf", "Measured on-device diagnostic latency breakdown"),
    ("Table 13 footprint", "Hardware resource utilization"),
    ("Table 14 adaptation", "Closed-form adaptation computational cost"),
    ("Table 15 calibration", "Predictive uncertainty, probabilistic calibration"),
    ("Table 16 threshold", "Selective routing policy sensitivity"),
    ("Table 17 tier routing", "Tier-separated performance"),
    ("Table 18 transductive sens", "Sensitivity of transductive accuracy"),
    ("Table 19 aug sens", "Sensitivity of covariance conditioning"),
    ("Table A.21 shot ladder", "Full PlantVillage 5-way shot ladder"),
    ("Table A.23 27way", "PlantDoc 27-way 5-shot stress test across 30 independent"),
    ("Table A.24 hyperparams", "System hyperparameters and implementation"),
    ("Table A.25 provenance", "Provenance of reported values"),
    ("App A.3 Release Robustness", "PlantDoc Release Robustness"),
    ("App A.5 Models/Hyperparams", "Models and Hyperparameters"),
    ("ECE/MCE/Brier eq (20)", "multiclass Brier Score"),
    ("Table 4 fair baselines", "Comparison with inductive and transductive"),
    ("Table 6 plantdoc_context", "In-the-wild field evaluation"),
    ("Table 7 plantdoc_laplacian", "Transductive comparison against LaplacianShot"),
    ("Table 9 ablation", "Systematic ablation"),
    ("Table 10 feature ablation", "Contribution of each foundation encoder"),
    ("Table 11 quantization", "Full-pipeline diagnostic accuracy"),
    ("Table 20 per-class", "per-class diagnostic metrics"),
    ("152.01 ms", "152.01"),
    ("4.26 FPS", "4.26"),
    ("145.37 ms", "145.37"),
    ("196.36", "196.36"),
    ("500 MB budget", "500"),
]

print("\n=== PROBE -> printed page(s) ===")
for name, needle in probes:
    hits = []
    for i, p in enumerate(pages):
        if needle in p:
            f = footer(p)
            hits.append(f"phys{i+1}/printed{f}")
    print(f"  {name:<34} -> {', '.join(hits[:5]) if hits else 'NOT FOUND'}")
