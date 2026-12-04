import subprocess, pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
pdf = base / "paper/sections/main_eaai_elsarticle.pdf"
out = base / "scratchpad/paper.txt"

subprocess.run(["pdftotext", "-layout", str(pdf), str(out)], check=True)
txt = out.read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")
print(f"pages extracted: {len(pages)}")

probes = [
    ("Highlights", "Highlights"),
    ("Abstract", "Abstract"),
    ("Eq.3 FNR", "agronomic safety"),
    ("Real-Time Stream Latency bullet", "Real-Time Stream Latency"),
    ("Notation L_max", "Real-time stream-level average latency budget"),
    ("Notation M_max", "Mobile resident memory budget"),
    ("PlantDoc 27-way 30-seed", "27-way 5-shot stress test"),
    ("Equal-coverage", "Equal-coverage analysis"),
    ("Crop-guided", "Crop-guided analysis"),
    ("Hyperparameters note", "verified support dominance"),
    ("Operational Edge Deployment", "Operational Edge Deployment"),
    ("Pseudo-replication", "Statistical pseudo-replication"),
    ("Table 3 comparative", "Controlled comparison with few-shot baseline paradigms"),
    ("Table 5 batchsize", "sequential and buffered query streaming"),
    ("Table 8 paired", "Paired statistical evaluation"),
    ("Table 12 device_perf", "Measured on-device diagnostic latency breakdown"),
    ("Table 13 footprint", "Hardware resource utilization"),
    ("Table 14 adaptation", "Closed-form adaptation computational cost"),
    ("Table 15 calibration", "Predictive uncertainty, probabilistic calibration"),
    ("Table 16 threshold", "Selective routing policy sensitivity"),
    ("Table 17 tier routing", "Tier-separated performance"),
    ("Table 18 transductive sens", "Sensitivity of transductive accuracy"),
    ("Table 19 aug", "Sensitivity of covariance conditioning"),
    ("Table A.21 shot ladder", "Full PlantVillage 5-way shot ladder"),
    ("Table A.23 27way", "PlantDoc 27-way 5-shot stress test across 30"),
    ("Table A.24 hyper", "System hyperparameters and implementation"),
    ("Table A.25 provenance", "Provenance of reported values"),
    ("PlantDoc Release Robustness", "PlantDoc Release Robustness"),
    ("Models and Hyperparameters", "Models and Hyperparameters"),
    ("ECE eq", "Brier"),
    ("152.01 stream", "152.01"),
    ("4.26 sustained", "4.26"),
    ("145.37", "145.37"),
    ("Table 6 plantdoc_context", "In-the-wild field evaluation"),
    ("Table 11 quantization", "Full-pipeline diagnostic accuracy"),
    ("Table 20 per-class", "per-class diagnostic metrics"),
    ("Table 4 fair baselines", "Comparison with inductive and transductive"),
    ("Table 9 ablation", "Systematic ablation"),
    ("Table 10 feature ablation", "Contribution of each foundation encoder"),
    ("Table 7 plantdoc_laplacian", "Transductive comparison against LaplacianShot"),
]

print("\n=== REAL PAGE NUMBERS (PDF) ===")
for name, needle in probes:
    hits = [i + 1 for i, p in enumerate(pages) if needle in p]
    print(f"  {name:<34} -> pages {hits[:6]}")
