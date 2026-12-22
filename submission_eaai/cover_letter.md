# Cover Letter

December 22, 2026

To the Editor-in-Chief
**Engineering Applications of Artificial Intelligence**
Elsevier

Dear Editor,

We are pleased to submit our original research manuscript entitled **“BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis”** for consideration as an **Original Research article** in *Engineering Applications of Artificial Intelligence*.

**Contribution to artificial intelligence.** The manuscript presents a gradient-free, closed-form adaptation framework for frozen vision and vision--language foundation models in scarce-label regimes. Instead of iterative backpropagation or isotropic prototype matching, BioDINO-Edge resolves small-sample within-class covariance singularity by fitting separate regularized Fisher Linear Discriminant Analysis heads over frozen DINOv2-Small and BioCLIP representations via analytical Ledoit--Wolf shrinkage, combined with cached botanical text priors. To curb missed infections without forfeiting efficiency, it pairs a calibrated Tier-1 Mahalanobis head and Bayesian healthy-class cost weighting with a Shannon margin-entropy gate, non-healthy fast-exit filtering, and a bounded soft-anchored transductive recalibration loop.

**Contribution to engineering.** The framework is engineered and validated as a modular, offline Android diagnostic system running purely on mobile ARM64 CPUs via INT8-quantized ONNX Runtime and closed-form Cholesky updates, without cloud connectivity, GPU, or NPU acceleration. Routine diseased foliage exits rapidly through a lightweight base Tier-1 module, while uncertain or apparently healthy leaves escalate to an optional Tier-2 companion module for multimodal verification. Across controlled laboratory imagery, sequential query streams, and unconstrained in-the-wild field benchmarks, as well as physical profiling on contrasting upper-mid-range and budget smartphones, BioDINO-Edge delivers sub-second on-device algebraic adaptation, low-latency inference, bounded memory usage, and consistently low false-negative rates under INT8 quantization.

This work aligns directly with the aims and scope of *Engineering Applications of Artificial Intelligence* by uniting principled statistical machine learning with safety-aware edge-systems engineering for precision agriculture.

We confirm that:
- the manuscript is original, has not been published previously, and is not under consideration for publication elsewhere;
- all authors have read and approved the manuscript and its submission to *Engineering Applications of Artificial Intelligence*;
- an anonymized manuscript (`.pdf` / `.tex`) has been prepared separately from the Title Page for double-anonymized peer review;
- the complete open-source repository (mobile application, model export scripts, and evaluation benchmarks) is provided on the Title Page for editorial verification and withheld from the anonymized manuscript for double-anonymized peer review;
- the authors declare no competing financial or personal interests;
- only public datasets (PlantVillage and official PlantDoc) are used in accordance with their terms, and disclosure of generative AI use (Google Gemini) is included before the reference list.

Thank you for your time and consideration. We look forward to the editorial assessment and reviewers' comments.

Sincerely,

**Reyhane Javidi Alsaadi** (Corresponding Author)
Department of Computer Engineering, Dr. Shariaty Technical College, National University of Skills, Tehran, Iran
Email: reyhane.code@gmail.com | ORCID: 0009-0000-0296-7467

On behalf of all authors: Reyhane Javidi Alsaadi and Mohammad Reza Samadzadeh.
