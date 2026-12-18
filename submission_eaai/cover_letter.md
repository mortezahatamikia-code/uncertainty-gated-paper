# Cover Letter

December 14, 2026

To the Editor-in-Chief
**Engineering Applications of Artificial Intelligence**
Elsevier

Dear Editor,

We are pleased to submit our original research manuscript entitled **“BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis”** for consideration as an **Original Research article** in *Engineering Applications of Artificial Intelligence*.

**Contribution to artificial intelligence.** The manuscript proposes a gradient-free, closed-form adaptation framework for frozen vision and vision--language foundation models under scarce supervision ($K = 5$ labeled leaves per class). To resolve small-sample within-class covariance singularity ($N < d$) without distorting inter-encoder geometry, BioDINO-Edge fits separate regularized Fisher Linear Discriminant Analysis (Fisher-LDA) heads over frozen 384-dimensional DINOv2-Small and 512-dimensional BioCLIP ViT-B/16 embeddings via analytical Ledoit--Wolf covariance shrinkage ($s_{\text{split}} = 0.02$, combined with cached botanical text priors). It further introduces a calibrated Tier-1 Mahalanobis head ($s_{\text{cal}} = 0.0438$) paired with Bayesian healthy-class cost weighting ($\beta_h = 0.70$), a Shannon margin-entropy confidence gate ($\tau = 0.90$), a non-healthy fast-exit safety rule, and a bounded FIFO soft-anchored transductive recalibration loop—requiring no backbone fine-tuning and no backpropagation.

**Contribution to engineering.** The framework is deployed as a modular, offline Android edge system comprising a ~22.8 MB base application (22.05 MB Tier-1 INT8 ONNX binary) and an optional 85.3 MB Tier-2 companion module executing via CPU-only INT8 ONNX Runtime and EJML Cholesky factorization. Profiled on a physical Samsung Galaxy S24 FE (ARM64 CPU, no GPU/NPU acceleration) across a stratified 110-image held-out test set (10 images per class), closed-form split-backbone algebraic head adaptation finishes in 0.14 s (0.32 s joint upper bound, after ~7.59 s of 8-view support feature extraction per five-leaf novel class), while the safety-gated cascade achieves 46.36% on-device fast-exit (89.07 ms measured cascade latency, 44.01 ms Tier-1, 127.37 ms Tier-2, and 86.47 ms stage-weighted intermittent latency at 11.56 FPS under 30-episode stream coverage) within 432.98 MB peak runtime memory. Across 30 11-class PlantVillage episodes under the 8-view protocol, BioDINO-Edge achieves 96.72% ± 0.91% accuracy and 0.65% ± 0.30% false-negative rate (FNR), and achieves 84.13% ± 10.45% cascaded accuracy (84.91% ± 10.21% transductive, 0.92% ± 3.11% FNR) on the official PlantDoc field benchmark (5-way 5-shot; 57.25% ± 2.98% across 30 27-way draws, and 58.46% on 225 MD5-deduplicated queries), alongside end-to-end FP32-vs-INT8 ONNX verification.

We believe this work aligns directly with the scope of *Engineering Applications of Artificial Intelligence* by combining principled statistical AI with rigorous real-world edge-systems profiling under explicit safety (FNR), latency, and memory constraints.

We confirm that:
- the manuscript is original, has not been published previously (nor posted as an identifying public preprint under double-anonymized submission), and is not under consideration elsewhere;
- all authors have approved the manuscript and its submission to *Engineering Applications of Artificial Intelligence*;
- the authors have prepared an anonymized manuscript (`*.pdf` / `*.tex`) separately from the Title Page for double-anonymized peer review;
- the authors declare no competing financial or personal interests;
- the study uses only public datasets (PlantVillage and official PlantDoc) in accordance with their terms;
- the use of AI-assisted tools in manuscript preparation is declared before the reference list.

Thank you for considering our manuscript. We look forward to the editorial assessment and reviewers' comments.

Sincerely,

**Reyhane Javidi Alsaadi** (Corresponding Author)
Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
Email: reyhane.code@gmail.com
ORCID: https://orcid.org/0009-0000-0296-7467

On behalf of all authors: Reyhane Javidi Alsaadi and Mohammad Reza Samadzadeh.
