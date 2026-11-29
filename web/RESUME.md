# Academic Curriculum Vitae & Research Dossier
**Reyhane Javidi Alsaadi (ریحانه جاویدی السعدی)**  
*Computer Engineering Scholar $\cdot$ Vision Foundation Models Researcher $\cdot$ Full-Stack AI Systems Engineer*  

---

## 1. Executive Contact & Scholastic Identity

* **Full Name:** Reyhane Javidi Alsaadi (Reyhane Javidi)
* **Email:** [reyhane.code@gmail.com](mailto:reyhane.code@gmail.com)
* **Academic Portfolio & Web Dossier:** [https://reyhane-alsaadi.github.io/](https://reyhane-alsaadi.github.io/)
* **GitHub Profile:** [https://github.com/reyhane-code](https://github.com/reyhane-code)
* **LinkedIn:** [https://www.linkedin.com/in/reyhane-javidi](https://www.linkedin.com/in/reyhane-javidi)
* **Institutional Affiliation:** Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
* **Target Program:** Graduate Research Assistantship (Direct Ph.D. / M.Sc. in Computer Science & Artificial Intelligence) starting **Fall 2026 / Spring 2027**.
* **Primary Research Interests:** Vision Foundation Models (DINOv2, BioCLIP), Resource-Constrained Edge AI, Few-Shot Learning (FSL), Analytical Covariance Shrinkage (Ledoit-Wolf), Model Uncertainty Calibration, Scalable Full-Stack Web Systems.

---

## 2. Scholastic Standing & Academic Honors

* **Academic Standing:** Ranked in the **Top 5% of Cohort / Rank 1** across both B.Sc. and Associate degree programs (Summa Cum Laude equivalent).
* **B.Sc. Cumulative GPA:** **19.16 / 20.00** (~**3.97 / 4.00**) across 50 graded core credits (senior undergraduate year ongoing).
* **Associate Cumulative GPA:** **18.96 / 20.00** (~**3.91 / 4.00**) across 70 fully conferred credits (completed 2024).
* **Presidential Letter of Commendation (Ref: 5039/202/1615):** Formally awarded by the President of Dr. Shariaty Technical University in recognition of sustained instructional excellence, collaborative research with faculty, and peer mentorship.
* **Official Teaching Assistantship Distinction:** Appointed Teaching Assistant (TA) for Game Development & Interactive Graphics under Prof. Toktam Zoghi, validated with the official seal of the Office of Academic Affairs.

---

## 3. Formal Academic Education & Coursework Transcripts

### 3.1. Bachelor of Science (B.Sc.) in Computer Engineering — Software
* **Institution:** Dr. Shariaty Technical University, Tehran, Iran
* **Department:** Department of Computer Engineering
* **Duration:** 2024 — Expected 2026 (Senior Undergraduate, Final Semester)
* **Cumulative GPA:** **19.16 / 20.00** (~**3.97 / 4.00**)
* **Cohort Rank:** **Top 5% Distinction / Rank 1**
* **Verification Artifact:** Official transcript scan accessible in the web dossier (`nomerat-2.jpg`).

#### Selected Core Coursework (Exact Marks / 20.00):
| Course Title | Grade (out of 20.00) | Category | Verification / Distinction |
| :--- | :---: | :--- | :--- |
| **Algorithm Design** | **20.00** | Core Theoretical CS | Perfect Score |
| **Artificial Intelligence** | **20.00** | Machine Learning & AI | Perfect Score |
| **AI Laboratory** | **20.00** | Practical Machine Learning | Perfect Score |
| **Theory of Automata & Formal Languages** | **20.00** | Theoretical CS | Perfect Score |
| **Software Engineering** | **20.00** | Software Systems Design | Perfect Score |
| **Game Development** | **20.00** | Interactive Graphics | Perfect Score (Appointed TA) |
| **Internet of Things (IoT)** | **20.00** | Embedded & Edge Systems | Perfect Score |
| **Probability & Engineering Statistics** | **19.50** | Mathematics & Modeling | High Distinction |
| **Discrete Mathematics** | **19.00** | Theoretical Mathematics | High Distinction |
| **Internet Engineering** | **19.00** | Distributed Systems | High Distinction |

---

### 3.2. Associate of Science (A.Sc.) in Computer Software Applications
* **Institution:** Dr. Shariaty Technical University, Tehran, Iran
* **Department:** Department of Computer Engineering
* **Duration:** 2022 — 2024 (Graduated & Conferred)
* **Cumulative GPA:** **18.96 / 20.00** (~**3.91 / 4.00**)
* **Total Credits:** **70 Units Completed**
* **Cohort Rank:** **Top 5% Departmental Distinction / Rank 1**
* **Verification Artifact:** Official registry transcript scan (`nomerat-1.jpg`).

#### Selected Core Coursework (Exact Marks / 20.00):
| Course Title | Grade (out of 20.00) | Category | Notes |
| :--- | :---: | :--- | :--- |
| **Data Structures** | **20.00** | Fundamental CS | Perfect Score |
| **Advanced Programming** | **20.00** | Software Architecture | Perfect Score |
| **Digital Logic Circuits** | **20.00** | Computer Hardware | Perfect Score |
| **Database Systems** | **20.00** | Relational Systems | Perfect Score |
| **Hardware & Embedded Programming** | **20.00** | Systems Programming | Perfect Score |
| **Mobile Application Development** | **20.00** | Mobile Engineering | Perfect Score |
| **Systems Analysis & Design** | **20.00** | Software Engineering | Perfect Score |
| **Final Capstone Project** | **20.00** | Applied Software Systems | Perfect Score |
| **Computer Networks** | **19.50** | Network Architectures | High Distinction |
| **Network Security** | **19.25** | Cybersecurity | High Distinction |

---

## 4. Publications & Research Manuscripts

### BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis
* **Authors:** **Reyhane Javidi Alsaadi** (Lead / First & Corresponding Author) and Mohammad Reza Samadzadeh
* **Affiliation:** Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
* **Target Venue:** *Engineering Applications of Artificial Intelligence (Elsevier, EAAI)*
* **Code & Artifact Repository:** [https://github.com/reyhane-code/BioDINO-Edge](https://github.com/reyhane-code/BioDINO-Edge)
* **Full Manuscript:** Elsevier elsarticle formatting (`main_eaai_elsarticle.tex`, 98 KB)

#### Key Methodological Innovations & Quantitative Results:
1. **Parameter-Free Closed-Form Covariance Shrinkage:**
   - On an 896-d multimodal manifold fusing **DINOv2 Small** (spatial lesion contours) and **BioCLIP ViT-B/16** (taxonomic hierarchies), empirical covariance $\mathbf{S}_W$ is singular ($N \ll d$). Formulated analytical **Ledoit-Wolf shrinkage** in closed form ($\hat{\mathbf{\Sigma}} = (1 - \rho^*)\mathbf{S}_W + \rho^* \nu \mathbf{I}_{896}$), computing Fisher linear discriminant boundaries in **0.53 s** on mobile CPU with zero backpropagation or GPU requirement.
2. **Predictive Shannon-Margin Confidence Gating:**
   - Integrated a joint normalized Shannon entropy and top-2 margin gate ($C(x)$) directing routine foliage through a **59.78 ms Tier-1 fast path** ($\approx$16.7 FPS), reserving the Tier-2 consensus path only for occluded or ambiguous queries.
3. **Soft-Anchored Transductive Recalibration:**
   - High-confidence streaming queries are buffered as anchors ($3\times$ weight on confirmed support vectors) to recalibrate Tier-2 projections transductively in under 0.6 s without backpropagation.
4. **Empirical Benchmarks:**
   - Reached **97.41% $\pm$ 0.71%** 30-episode mean accuracy (peak **98.67%**, macro F1 **98.41%**) with a **0.702%** false-negative disease rate on 11-class PlantVillage.
   - On unconstrained in-the-wild PlantDoc, reached **83.61% $\pm$ 11.69%** (5-way 5-shot) and **56.35%** (27-way global).
5. **Physical Hardware Testbed Profiling:**
   - Benchmarked on a physical Samsung Galaxy S24 FE (Exynos 2400e, 4-thread CPU INT8 via ONNX Runtime 1.18.0) within a $\approx$22.8 MB base package ($\approx$107 MB total model footprint: $\approx$23 MB base + $\approx$85 MB companion).

---

## 5. Teaching Experience & Academic Mentorship

### Teaching Assistant (TA) — Game Development & Interactive Graphics Programming
* **Department:** Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
* **Supervising Faculty:** Prof. Toktam Zoghi (Assistant Professor, Dept. of Computer Engineering)
* **Term:** Spring 2026 Academic Semester
* **Official Verification:** Certificate of Assistantship signed by faculty and stamped with the official seal of the **Office of Academic Affairs (اداره امور آموزش)** (`ta_certificate_en.png`).

#### Instructional Responsibilities:
1. **Curriculum & Laboratory Design:** Formulated algorithmic problem sets, interactive state machines, and graphics rendering exercises.
2. **Mentorship & Office Hours:** Led weekly debugging workshops and guided laboratory sessions for over 40 undergraduate students.
3. **Submission Audits:** Established testing benchmarks, verified edge cases, and graded student codebases and capstone implementations.

---

## 6. Selected Engineering & Web Development Projects

### 6.1. Full-Stack Academic Portfolio & Interactive Research Showcase
* **Stack:** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS, GitHub Actions CI/CD.
* **Live Deployment:** [https://reyhane-alsaadi.github.io/](https://reyhane-alsaadi.github.io/)
* **Highlights:**
  - Designed and deployed an offline-ready, responsive academic web application showcasing research monographs, interactive data visualizers, and verified transcript registries.
  - Implemented static export optimizations, automated CI/CD workflows, and accessible responsive layouts with zero layout shift (CLS 0.00).

### 6.2. BioDINO-Edge Mobile Deployment & Edge Benchmarking Testbed
* **Stack:** PyTorch, ONNX Runtime Mobile, Dynamic INT8 Quantization, Android NNAPI.
* **Highlights:**
  - Quantized dual-foundation vision backbones into an INT8 ONNX pipeline and profiled on-device latency across mobile CPU threads and NNAPI delegates, sustaining 59.78 ms fast-path inference on mobile hardware.
  - Built an offline Android demonstration testbed to validate on-device query streaming, input luminance filtering, and confidence-gated two-tier cascade execution without cloud communication.

### 6.3. Scalable Web Services & Microservices Backend
* **Stack:** Node.js, NestJS, TypeScript, PostgreSQL, Redis, RESTful APIs, Docker.
* **Highlights:**
  - Architected modular backend services applying strict dependency injection, domain-driven boundaries, and secure REST APIs.
  - Designed relational schemas and indexes in PostgreSQL; integrated Redis for low-latency session caching and request queuing.

---

## 7. Technical Competencies & Taxonomy

* **Artificial Intelligence & Computer Vision:** PyTorch, TorchVision, Timm, OpenCLIP, Vision Transformers (ViT), DINOv2, BioCLIP, Few-Shot Learning, Regularized Fisher-LDA, Ledoit-Wolf Shrinkage, Model Uncertainty Calibration, Scikit-Learn, NumPy, SciPy.
* **Edge ML Deployment:** ONNX, ONNX Runtime Mobile, Dynamic INT8 Quantization, Edge Latency & PSS Memory Profiling, Hardware Benchmarking (ARM Cortex SoCs).
* **Web & Full-Stack Development:** Next.js 16 (App Router, Static Export), React 19, TypeScript, JavaScript (ES6+), Tailwind CSS, Node.js, NestJS, Express, PostgreSQL, Redis, RESTful APIs, Responsive UI/UX.
* **Tooling, Systems & Writing:** Git, GitHub Actions (CI/CD), Linux / Bash, LaTeX (Elsevier elsarticle, IEEEtran), BibTeX, Vite, npm/pnpm.

---

## 8. Languages & Standardized Testing

* **English:** Professional Working & Academic Proficiency.
  * **TOEFL iBT:** In Preparation (Examination date to be finalized).
* **Persian (Farsi):** Native Proficiency.
* **Official Verification Credentials:** Academic transcripts, Faculty Teaching Assistantship verification, and Presidential Commendation Letter are officially translated and available upon request.

---
*Verified Academic Record $\cdot$ Department of Computer Engineering $\cdot$ Dr. Shariaty Technical University*
