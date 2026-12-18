"use client";

import React from "react";
import Link from "next/link";
import {
  IconDownload,
  IconGraduation,
  IconPaper,
  IconAward,
  IconGithub,
  IconLinkedin,
  IconMail,
  IconArrowLeft,
  IconApp,
} from "@/components/Icons";

export default function CVPage() {
  const handlePrint = () => {
    window.print();
  };

  return (
    <main className="min-h-screen bg-[#fafaf9] text-zinc-900 py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Navigation & Action Bar */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-zinc-200 pb-5">
          <Link
            href="/"
            className="inline-flex items-center space-x-2 text-xs font-mono font-medium text-zinc-600 hover:text-zinc-950 transition-colors"
          >
            <IconArrowLeft className="w-4 h-4" />
            <span>Back to Portfolio Dossier</span>
          </Link>

          <div className="flex flex-wrap items-center gap-2.5">
            <a
              href="mailto:reyhane.code@gmail.com?subject=Request%20Full%20CV%20%26%20Confidential%20Manuscript&body=Dear%20Reyhane,%0A%0AI%20reviewed%20your%20public%20CV%20and%20would%20like%20to%20request%20your%20full%20quantitative%20CV%20and%20submitted%20manuscript%20PDF.%0A%0ABest%20regards,"
              className="inline-flex items-center space-x-1.5 px-3 py-2 rounded bg-white text-zinc-900 border border-zinc-300 hover:border-zinc-950 hover:bg-zinc-50 text-xs font-mono font-medium transition-colors shadow-2xs"
            >
              <IconMail className="w-3.5 h-3.5 text-zinc-700" />
              <span>Request Full CV &amp; Manuscript</span>
            </a>

            <button
              onClick={handlePrint}
              className="inline-flex items-center space-x-1.5 px-3 py-2 rounded bg-white text-zinc-800 border border-zinc-300 hover:border-zinc-950 hover:bg-zinc-50 text-xs font-mono font-medium transition-colors cursor-pointer shadow-2xs"
              title="Print official 2-page CV (Ctrl+P)"
            >
              <span>Print (Ctrl+P)</span>
            </button>

            <a
              href="/Reyhane_Javidi_Alsaadi_CV.pdf"
              target="_blank"
              download
              className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded bg-zinc-950 text-white hover:bg-zinc-800 text-xs font-mono font-medium transition-colors shadow-2xs"
            >
              <IconDownload className="w-3.5 h-3.5" />
              <span>Download Public PDF</span>
            </a>
          </div>
        </div>

        {/* CV Document Container */}
        <div className="border border-zinc-200 bg-white p-6 sm:p-10 shadow-xs space-y-8 font-sans">
          {/* Header */}
          <div className="border-b border-zinc-200 pb-6 text-center space-y-2">
            <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-zinc-950">
              Reyhane Javidi Alsaadi
            </h1>
            <p className="text-xs sm:text-sm text-zinc-600 font-medium">
              B.Sc. Candidate in Computer Software Engineering • Computer Vision &amp; Edge AI
            </p>
            <p className="text-xs text-zinc-500 font-mono">
              Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3 pt-2 text-xs font-mono text-zinc-700">
              <a
                href="mailto:reyhane.code@gmail.com"
                className="hover:text-zinc-950 underline underline-offset-2"
              >
                reyhane.code@gmail.com
              </a>
              <span>•</span>
              <a
                href="https://github.com/reyhane-code"
                target="_blank"
                rel="noreferrer"
                className="hover:text-zinc-950 underline underline-offset-2"
              >
                github.com/reyhane-code
              </a>
              <span>•</span>
              <a
                href="https://www.linkedin.com/in/reyhane-javidi"
                target="_blank"
                rel="noreferrer"
                className="hover:text-zinc-950 underline underline-offset-2"
              >
                linkedin.com/in/reyhane-javidi
              </a>
              <span>•</span>
              <Link href="/" className="hover:text-zinc-950 underline underline-offset-2">
                reyhane-code.github.io
              </Link>
            </div>
          </div>

          {/* Research Interests */}
          <section className="space-y-2">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Research Interests
            </h2>
            <p className="text-xs sm:text-sm text-zinc-700 leading-relaxed">
              Computer Vision, Vision Foundation Models, Few-Shot Learning, Resource-Constrained Edge AI, Analytical Covariance Regularization, Uncertainty Calibration, and Applied Software Systems.
            </p>
          </section>

          {/* Education */}
          <section className="space-y-4">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Education
            </h2>

            <div className="space-y-2">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs sm:text-sm font-semibold text-zinc-950">
                <span>Dr. Shariaty Technical University</span>
                <span className="font-mono text-xs text-zinc-600 font-normal">Tehran, Iran</span>
              </div>
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs italic text-zinc-700">
                <span>B.Sc. in Computer Software Engineering (Kardani-be-Karshenasi top-up track)</span>
                <span className="font-mono not-italic font-bold text-zinc-950">2024–Feb 2027 (Expected)</span>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  <strong>Academic Standing:</strong> Two-year post-A.Sc. continuation program; Cumulative GPA <strong>19.16/20.00</strong> (20-point scale); <strong>Rank 1 in Department</strong> (Top 5% distinction, Dean&apos;s Honor List; 55 graded credits passed, 13 enrolled).
                </li>
                <li>
                  <strong>Selected Coursework (20.00/20.00 unless noted):</strong> Algorithm Design, Artificial Intelligence, AI Laboratory, Theory of Automata &amp; Formal Languages, Software Engineering, Internet of Things (IoT), Probability &amp; Statistics (<strong>19.50/20</strong>), Discrete Mathematics (<strong>19.00/20</strong>).
                </li>
              </ul>
            </div>

            <div className="space-y-2 pt-2 border-t border-zinc-100">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs sm:text-sm font-semibold text-zinc-950">
                <span>Dr. Shariaty Technical University</span>
                <span className="font-mono text-xs text-zinc-600 font-normal">Tehran, Iran</span>
              </div>
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs italic text-zinc-700">
                <span>Associate of Science (A.Sc.) in Computer Software Applications</span>
                <span className="font-mono not-italic font-bold text-zinc-950">2022–2024 (Conferred Feb 2024)</span>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  <strong>Academic Standing:</strong> Cumulative GPA <strong>18.96/20.00</strong> (20-point scale); <strong>Rank 1 in Department</strong> (Top 5% distinction; 70 graded credits conferred).
                </li>
                <li>
                  <strong>Selected Coursework (20.00/20.00 unless noted):</strong> Data Structures &amp; Algorithms, Advanced Programming, Database Systems, Hardware-Level Programming, Digital Logic Circuits, Systems Analysis &amp; Design, Computer Networks (<strong>19.50/20</strong>), Network Security (<strong>19.25/20</strong>).
                </li>
              </ul>
            </div>
          </section>

          {/* Honors & Commendations */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Honors &amp; Commendations
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1.5 list-disc list-inside">
              <li>
                <strong>Presidential Letter of Commendation (Ref: 5039/202/1615):</strong> Awarded and sealed by the President of Dr. Shariaty Technical Faculty for instructional excellence, faculty pedagogical collaboration, and peer mentorship.
              </li>
              <li>
                <strong>Departmental First-Rank Standing:</strong> Ranked 1st across the Department of Computer Engineering in both A.Sc. and B.Sc. programs, achieving 20.00/20.00 marks in core theoretical CS, AI, and software engineering courses.
              </li>
            </ul>
          </section>

          {/* Research Manuscripts */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Research Manuscripts
            </h2>

            <div className="space-y-2">
              <div className="text-xs sm:text-sm font-bold text-zinc-950 leading-snug">
                Backpropagation-Free Few-Shot Visual Classification via Multi-Tier Edge Adaptation
              </div>
              <div className="text-xs text-zinc-800 font-medium">
                <strong>Reyhane Javidi Alsaadi</strong> (First &amp; Corresponding Author), Mohammad Reza Samadzadeh
              </div>
              <div className="flex flex-wrap items-center gap-2 text-xs font-mono text-zinc-600">
                <span>Status: Under double-blind peer review (Elsevier EAAI)</span>
                <span>•</span>
                <a
                  href="mailto:reyhane.code@gmail.com?subject=Request%20Full%20CV%20%26%20Confidential%20Manuscript&body=Dear%20Reyhane,%0A%0AI%20would%20like%20to%20request%20your%20full%20quantitative%20CV%20and%20submitted%20manuscript%20PDF.%0A%0ABest%20regards,"
                  className="text-zinc-950 underline underline-offset-2 hover:text-zinc-700"
                >
                  Full CV &amp; PDF: Request via Email
                </a>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  Designed a backpropagation-free two-tier cascade adapting frozen self-supervised visual and vision–language encoders for on-device few-shot classification without GPU fine-tuning.
                </li>
                <li>
                  Formulated closed-form regularized Fisher-LDA heads with analytical covariance shrinkage and entropy–margin uncertainty gating for rapid novel-class enrollment on mobile CPUs.
                </li>
                <li>
                  Deployed via static INT8 ONNX quantization on ARM64 Android; quantitative metrics, benchmark tables, and confidential manuscript PDF are withheld publicly during double-blind review and shared upon faculty request.
                </li>
              </ul>
            </div>
          </section>

          {/* Teaching Experience */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Teaching Experience &amp; Academic Mentorship
            </h2>

            <div className="space-y-2">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs sm:text-sm font-semibold text-zinc-950">
                <span>Department of Computer Engineering, Dr. Shariaty Technical University</span>
                <span className="font-mono text-xs text-zinc-600 font-normal">Tehran, Iran</span>
              </div>
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs italic text-zinc-700">
                <span>Teaching Assistant (TA) — Game Development</span>
                <span className="font-mono not-italic font-bold text-zinc-950">Spring 2026 (Feb–Jul 2026)</span>
              </div>
              <p className="text-xs text-zinc-600 font-medium">
                Supervising Faculty: Prof. Toktam Zoghi (Assistant Professor, Dept. of Computer Engineering)
              </p>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>Formulated practical programming assignments and laboratory exercises in algorithmic game architecture and graphics rendering.</li>
                <li>Evaluated and graded student code submissions, providing structured technical feedback throughout the semester.</li>
                <li>Conducted weekly office hours, tutorials, and debugging workshops for over 40 undergraduate engineering students.</li>
                <li>Co-supervised and assessed final course capstone projects; verified by an official certificate sealed by the Office of Academic Affairs.</li>
              </ul>
            </div>
          </section>

          {/* Selected Engineering & Research Systems */}
          <section className="space-y-4">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Selected Engineering &amp; Research Systems
            </h2>

            <div className="space-y-1">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>On-Device Few-Shot Edge Vision Client (Android)</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">Kotlin, Compose, ONNX Runtime Mobile, EJML</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Built an offline Android client executing static INT8 ONNX vision backbones on ARM64 CPU threads with direct byte buffers, front-end image-quality checks, and on-device Cholesky closed-form enrollment without cloud inference. Partitioned deployment into a lightweight base application and an optional Tier-2 companion module to keep the primary package compact while preserving full cascade fallback.
              </p>
            </div>

            <div className="space-y-1 pt-2 border-t border-zinc-100">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>Edge Quantization &amp; Few-Shot Evaluation Pipeline</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">Python, PyTorch, OpenCLIP, ONNX Runtime</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Implemented a reproducible benchmark and static INT8 calibration pipeline supporting episodic few-shot evaluation, FP32-vs-INT8 parity checks, and hardware latency/memory profiling scripts.
              </p>
            </div>

            <div className="space-y-1 pt-2 border-t border-zinc-100">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>Academic Portfolio &amp; Interactive Research Portal</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">Next.js 16, TypeScript, Tailwind CSS, GitHub Actions</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Engineered and deployed a static-exported academic web portal (reyhane-code.github.io) presenting research summaries, interactive visualizers, and unofficial English translations of university documents via automated GitHub Actions CI/CD.
              </p>
            </div>
          </section>

          {/* Technical Skills */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Technical Skills
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1.5 list-disc list-inside">
              <li>
                <strong>AI &amp; Computer Vision:</strong> PyTorch, TorchVision, Timm, OpenCLIP, Vision Transformers (ViT), Self-Supervised &amp; VLM Encoders, Few-Shot Learning (Fisher-LDA), Covariance Regularization, Uncertainty Calibration, Scikit-Learn, NumPy, SciPy.
              </li>
              <li>
                <strong>Edge ML Deployment:</strong> ONNX, ONNX Runtime Mobile, Static INT8 Quantization (CPUExecutionProvider), Latency &amp; PSS Memory Profiling, ARM64 Mobile Benchmarking.
              </li>
              <li>
                <strong>Web &amp; Full-Stack Engineering:</strong> Next.js 16 (App Router, Static Export), React 19, TypeScript, JavaScript (ES6+), Tailwind CSS, Node.js, NestJS, Express, PostgreSQL, Redis, REST APIs.
              </li>
              <li>
                <strong>Tools &amp; Scientific Writing:</strong> Git, GitHub Actions (CI/CD), Linux / Bash, LaTeX, BibTeX, Vite, npm/pnpm.
              </li>
            </ul>
          </section>

          {/* Languages & Standardized Testing */}
          <section className="space-y-2">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Languages &amp; Standardized Testing
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
              <li>
                <strong>English:</strong> Professional working and academic proficiency; <strong>IELTS Academic:</strong> In preparation (exam date to be scheduled).
              </li>
              <li>
                <strong>Persian (Farsi):</strong> Native language.
              </li>
            </ul>
          </section>

          {/* Credentials & Academic References */}
          <section className="space-y-2">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Credentials &amp; Academic References
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
              <li>
                <strong>Academic Records:</strong> Unofficial English translations and original Persian scans of university transcripts, Presidential Commendation Letter, and Teaching Assistantship Certificate are accessible at <a href="https://reyhane-code.github.io" className="text-zinc-950 underline underline-offset-2">reyhane-code.github.io</a>.
              </li>
              <li>
                <strong>Full CV &amp; References:</strong> Complete quantitative CV, confidential working manuscript, and faculty letters of recommendation (including Prof. Toktam Zoghi) are available upon email request.
              </li>
            </ul>
          </section>
        </div>

        {/* Visual 2-Page CV Print Preview Cards */}
        <div className="space-y-4 pt-4 border-t border-zinc-200">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-zinc-950 font-mono uppercase tracking-wider">
                Official 2-Page Typeset CV (MiKTeX Print Artifact)
              </h3>
              <p className="text-xs text-zinc-500 font-mono">
                Exact pixel-perfect render of the compiled LaTeX A4 curriculum vitae
              </p>
            </div>
            <a
              href="/Reyhane_Javidi_Alsaadi_CV.pdf"
              target="_blank"
              download
              className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded bg-zinc-950 text-white text-xs font-mono hover:bg-zinc-800 transition-colors"
            >
              <IconDownload className="w-3.5 h-3.5" />
              <span>Download PDF</span>
            </a>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="border border-zinc-300 rounded bg-white p-2 shadow-xs space-y-2">
              <span className="text-[10px] font-mono text-zinc-500 font-bold block uppercase px-1">
                Page 1 — Education, Manuscript, Honors
              </span>
              <img
                src="/cv_print_p1.png"
                alt="Reyhane Javidi Alsaadi Academic CV Page 1"
                className="w-full h-auto rounded border border-zinc-200"
              />
            </div>

            <div className="border border-zinc-300 rounded bg-white p-2 shadow-xs space-y-2">
              <span className="text-[10px] font-mono text-zinc-500 font-bold block uppercase px-1">
                Page 2 — Teaching, Systems, Skills, References
              </span>
              <img
                src="/cv_print_p2.png"
                alt="Reyhane Javidi Alsaadi Academic CV Page 2"
                className="w-full h-auto rounded border border-zinc-200"
              />
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
