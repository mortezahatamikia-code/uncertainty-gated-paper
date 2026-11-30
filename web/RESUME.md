# Academic Curriculum Vitae & Research Dossier
**Reyhane Javidi Alsaadi (ریحانه جاویدی السعدی)**  
*Computer Engineering Scholar $\cdot$ Vision Foundation Models Researcher $\cdot$ Full-Stack AI Systems Engineer*  

---

## 1. Executive Contact & Scholastic Identity

* **Full Name:** Reyhane Javidi Alsaadi (Reyhane Javidi)
* **Email:** [reyhane.code@gmail.com](mailto:reyhane.code@gmail.com)
* **Academic Portfolio & Web Dossier:** [https://reyhane-code.github.io/](https://reyhane-code.github.io/)
* **GitHub Profile:** [https://github.com/reyhane-code](https://github.com/reyhane-code)
* **LinkedIn:** [https://www.linkedin.com/in/reyhane-javidi](https://www.linkedin.com/in/reyhane-javidi)
* **Institutional Affiliation:** Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
* **Target Program:** Graduate Research Assistantship (Direct Ph.D. / M.Sc. in Computer Science & Artificial Intelligence) starting **Spring 2027 / Fall 2027**.
* **Primary Research Interests:** Computer Vision, Vision Foundation Models (DINOv2, BioCLIP), Resource-Constrained Edge AI, Few-Shot Learning (FSL), Analytical Covariance Shrinkage (Ledoit-Wolf), Model Uncertainty Calibration, Scalable Full-Stack Systems.

---

## 2. Scholastic Standing & Academic Honors

* **Academic Standing:** Ranked in the **Top 5% of Cohort / Rank 1** across both B.Sc. and Associate degree programs (Summa Cum Laude equivalent).
* **B.Sc. Cumulative GPA:** **19.16 / 20.00** (~**3.97 / 4.00**) across 55 graded credits passed (senior undergraduate year ongoing, 13 enrolled units).
* **Associate Cumulative GPA:** **18.96 / 20.00** (~**3.91 / 4.00**) across 70 conferred credits (graduated Feb 2024).
* **Presidential Letter of Commendation (Ref: 5039/202/1615):** Formally awarded and sealed by the President of Dr. Shariaty Technical Faculty in recognition of sustained instructional excellence, collaborative pedagogical research with faculty, and peer mentorship.
* **Official Teaching Assistantship Distinction:** Formally appointed Teaching Assistant (TA) for Video Game Design & Interactive Graphics under Prof. Toktam Zoghi, validated with the official seal of the Office of Academic Affairs.

---

## 3. Formal Academic Education & Coursework Transcripts

### 3.1. Bachelor of Science (B.Sc.) in Computer Engineering — Software
* **Institution:** Dr. Shariaty Technical University, Tehran, Iran
* **Department:** Department of Computer Engineering
* **Duration:** 2024 — Expected 2026 (Senior Undergraduate, Final Academic Year)
* **Cumulative GPA:** **19.16 / 20.00** (~**3.97 / 4.00**)
* **Cohort Rank:** **Top 5% Distinction / Rank 1 (Dean's Honor List)**
* **Credits Completed:** **55 Graded Credits (Passed)**, 13 enrolled units in progress
* **Verification Artifact:** Official transcript scan accessible in the web dossier (`nomerat-2.jpg`, `Reyhane_Javidi_BSc_Transcript_English.pdf`).

#### Selected Core Coursework (Exact Marks / 20.00):
| Course Title | Grade (out of 20.00) | Category | Verification / Distinction |
| :--- | :---: | :--- | :--- |
| **Algorithm Design** | **20.00** | Core Theoretical CS | Perfect Score |
| **Artificial Intelligence** | **20.00** | Machine Learning & AI | Perfect Score |
| **AI Laboratory** | **20.00** | Practical Machine Learning | Perfect Score |
| **Theory of Automata & Formal Languages** | **20.00** | Theoretical CS | Perfect Score |
| **Software Engineering** | **20.00** | Software Systems Design | Perfect Score |
| **Video Game Design (TA Course)** | **20.00** | Interactive Graphics | Perfect Score (Appointed TA) |
| **Internet of Things (IoT)** | **20.00** | Embedded & Edge Systems | Perfect Score |
| **Probability & Statistics** | **19.50** | Mathematics & Modeling | High Distinction |
| **Discrete Mathematics** | **19.00** | Theoretical Mathematics | High Distinction |
| **Internet Engineering** | **19.00** | Distributed Systems | High Distinction |

---

### 3.2. Associate of Science (A.Sc.) in Computer Software Applications
* **Institution:** Dr. Shariaty Technical University, Tehran, Iran
* **Department:** Department of Computer Engineering
* **Duration:** 2022 — 2024 (Graduated & Conferred Feb 2024)
* **Cumulative GPA:** **18.96 / 20.00** (~**3.91 / 4.00**)
* **Total Credits:** **70 Units Completed (Passed)**
* **Cohort Rank:** **Top 5% Departmental Distinction / Rank 1**
* **Verification Artifact:** Official registry transcript scan (`nomerat-1.jpg`, `Reyhane_Javidi_Associate_Transcript_English.pdf`).

#### Selected Core Coursework (Exact Marks / 20.00):
| Course Title | Grade (out of 20.00) | Category | Notes |
| :--- | :---: | :--- | :--- |
| **Data Structures & Algorithms** | **20.00** | Fundamental CS | Perfect Score |
| **Advanced Programming** | **20.00** | Software Architecture | Perfect Score |
| **Digital Logic Circuits** | **20.00** | Computer Hardware | Perfect Score |
| **Database Systems** | **20.00** | Relational Systems | Perfect Score |
| **Hardware-Level Programming** | **20.00** | Systems Programming | Perfect Score |
| **Mobile App Development Tools** | **20.00** | Mobile Engineering | Perfect Score |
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

#### Key Methodological Contributions & Results:
1. **Gradient-Free Foundation Model Cascade:**
   - Proposed a gradient-free cascade architecture that adapts frozen vision foundation models for few-shot edge classification without GPU fine-tuning or on-device backpropagation.
2. **Covariance-Regularized Projection:**
   - Formulated an analytical closed-form Fisher-LDA projection via parameter-free **Ledoit-Wolf covariance shrinkage** on an 896-d multimodal manifold fusing **DINOv2 Small** and **BioCLIP ViT-B/16**, computing discriminant boundaries in **0.53 s** on mobile CPU.
3. **Uncertainty-Gated Fast Path:**
   - Built a joint **Shannon entropy and top-2 margin uncertainty gate** directing routine foliage queries through a **59.78 ms Tier-1 fast path** ($\approx$16.7 FPS), reserving the Tier-2 consensus path only for ambiguous queries.
4. **Empirical Benchmarks:**
   - Reached **97.41% $\pm$ 0.71%** 30-episode mean accuracy (peak **98.67%**, macro F1 **98.41%**) with a **0.702%** false-negative rate on 11-class PlantVillage, and **83.61% $\pm$ 11.69%** on in-the-wild PlantDoc.
5. **Physical Android Testbed:**
   - Benchmarked on physical handset hardware (Samsung Galaxy S24 FE / Exynos 2400e), achieving fully offline execution within a $\approx$22.8 MB base package ($\approx$107 MB total model footprint).

---

## 5. Teaching Experience & Academic Mentorship

### Teaching Assistant (TA) — Video Game Design & Interactive Graphics
* **Department:** Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
* **Supervising Faculty:** Prof. Toktam Zoghi (Assistant Professor, Dept. of Computer Engineering)
* **Term:** Spring Semester 2026 (February — July 2026)
* **Official Verification:** Certificate of Assistantship signed by faculty and stamped with the official seal of the **Office of Academic Affairs (اداره امور آموزش)** (`ta_certificate_en.png`, `Reyhane_Javidi_TA_Certificate_English.pdf`).

#### Core Responsibilities:
1. **Assignment Formulation:** Designed and formulated practical programming assignments and laboratory exercises in algorithmic game architecture and graphics rendering.
2. **Grading & Code Evaluation:** Evaluated, tested, and graded student code submissions, providing detailed technical feedback throughout the semester.
3. **Student Tutoring & Mentorship:** Conducted weekly office hours, tutorial sessions, and debugging workshops to mentor over 40 undergraduate engineering students.
4. **Capstone Project Supervision:** Defined, supervised, and evaluated final course capstone projects in direct coordination with lead faculty.

---

## 6. Selected Engineering & Web Development Projects

### 6.1. BioDINO-Edge Mobile Deployment & Edge Benchmarking Testbed
* **Stack:** PyTorch, ONNX Runtime Mobile, Dynamic INT8 Quantization, Android NNAPI.
* **Highlights:**
  - Quantized dual-foundation vision backbones into an INT8 ONNX pipeline and profiled on-device latency across mobile CPU threads and NNAPI delegates, sustaining 59.78 ms fast-path inference on mobile hardware.
  - Built an offline Android demonstration testbed to validate on-device query streaming, input luminance filtering, and confidence-gated two-tier cascade execution without cloud communication.

### 6.2. Full-Stack Academic Portfolio & Interactive Research Showcase
* **Stack:** Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS, GitHub Actions CI/CD.
* **Live Deployment:** [https://reyhane-code.github.io/](https://reyhane-code.github.io/)
* **Highlights:**
  - Designed and deployed an offline-ready, responsive academic web application showcasing research monographs, interactive data visualizers, and verified transcript registries.
  - Implemented static export optimizations, automated CI/CD workflows, and accessible responsive layouts with zero layout shift (CLS 0.00).

### 6.3. Scalable Enterprise Web Services & Microservices Architecture
* **Stack:** Node.js, NestJS, TypeScript, PostgreSQL, Redis, RESTful APIs, Docker.
* **Highlights:**
  - Architected modular backend services applying strict dependency injection, domain-driven boundaries, and secure REST APIs.
  - Designed relational schemas and indexes in PostgreSQL; integrated Redis for low-latency session caching and request queuing.

---

## 7. Technical Competencies & Taxonomy

* **Artificial Intelligence & Computer Vision:** PyTorch, TorchVision, Timm, OpenCLIP, Vision Transformers (ViT), Foundation Models (DINOv2, BioCLIP), Few-Shot Learning (Fisher-LDA), Covariance Shrinkage (Ledoit-Wolf), Model Uncertainty Calibration, Scikit-Learn, NumPy, SciPy.
* **Edge ML Deployment:** ONNX, ONNX Runtime Mobile, Dynamic INT8 Quantization, Edge Latency & PSS Memory Profiling, Hardware Benchmarking (ARM Cortex SoCs).
* **Web & Full-Stack Development:** Next.js 16 (App Router, Static Export), React 19, TypeScript, JavaScript (ES6+), Tailwind CSS, Node.js, NestJS, Express, PostgreSQL, Redis, RESTful APIs, Responsive UI/UX.
* **Tooling, Systems & Writing:** Git, GitHub Actions (CI/CD), Linux / Bash, LaTeX (Elsevier elsarticle, IEEEtran), BibTeX, Vite, npm/pnpm.

---

## 8. Languages & Standardized Testing

* **English:** Professional Working & Academic Proficiency.
  * **IELTS Academic:** In Preparation (Exam date to be scheduled).
* **Persian (Farsi):** Native Proficiency.
* **Official Verification Credentials:** Academic transcripts (19.16 B.Sc. & 18.96 A.Sc.), Faculty Teaching Assistantship verification, and Presidential Commendation Letter are officially translated and available via the web portal: [https://reyhane-code.github.io/](https://reyhane-code.github.io/).

---
*Verified Academic Record $\cdot$ Department of Computer Engineering $\cdot$ Dr. Shariaty Technical University*
