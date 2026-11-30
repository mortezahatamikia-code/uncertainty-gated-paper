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

          <div className="flex items-center space-x-2.5">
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
              <span>Download Official PDF</span>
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
              Computer Engineering Scholar $\cdot$ Vision Foundation Models &amp; Full-Stack AI Systems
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
              Computer Vision, Vision Foundation Models (DINOv2, BioCLIP), Resource-Constrained Edge AI, Few-Shot Learning (FSL), Analytical Covariance Shrinkage (Ledoit-Wolf), Model Uncertainty Calibration, Scalable Full-Stack Systems.
            </p>
          </section>

          {/* Education & Scholastic Standing */}
          <section className="space-y-4">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Education &amp; Scholastic Standing
            </h2>

            <div className="space-y-2">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs sm:text-sm font-semibold text-zinc-950">
                <span>Dr. Shariaty Technical University</span>
                <span className="font-mono text-xs text-zinc-600 font-normal">Tehran, Iran</span>
              </div>
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs italic text-zinc-700">
                <span>Bachelor of Science (B.Sc.) in Computer Engineering — Software</span>
                <span className="font-mono not-italic font-bold text-zinc-950">2024 — Expected 2026</span>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  <strong>Cumulative GPA:</strong> <strong>19.16 / 20.00</strong> (~<strong>3.97 / 4.00</strong>) • <strong>Academic Standing:</strong> <strong>Rank 1 / Top 5% Distinction</strong> (Dean&apos;s Honor List, 55 Graded Credits Passed, 13 enrolled units in progress).
                </li>
                <li>
                  <strong>Selected Core Coursework (Grade 20.00 / 20.00):</strong> Algorithm Design, Artificial Intelligence, AI Laboratory, Theory of Automata &amp; Formal Languages, Software Engineering, Internet of Things (IoT), Probability &amp; Statistics (<strong>19.50/20</strong>), Discrete Mathematics (<strong>19.00/20</strong>).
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
                <span className="font-mono not-italic font-bold text-zinc-950">2022 — 2024 (Conferred Feb 2024)</span>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  <strong>Cumulative GPA:</strong> <strong>18.96 / 20.00</strong> (~<strong>3.91 / 4.00</strong>) • <strong>Academic Standing:</strong> <strong>Rank 1 / Top 5% Distinction</strong> (70 Graded Credits Conferred).
                </li>
                <li>
                  <strong>Selected Coursework (Grade 20.00 / 20.00):</strong> Data Structures &amp; Algorithms, Advanced Programming, Database Systems, Hardware-Level Programming, Digital Logic Circuits, Systems Analysis &amp; Design, Computer Networks (<strong>19.50/20</strong>), Network Security (<strong>19.25/20</strong>).
                </li>
              </ul>
            </div>
          </section>

          {/* Honors & Awards */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Honors, Awards &amp; Commendations
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1.5 list-disc list-inside">
              <li>
                <strong>Presidential Letter of Commendation (Official University Honor):</strong> Conferred and sealed by the President of Dr. Shariaty Technical Faculty (Ref: 5039/202/1615) for academic excellence, pedagogical collaboration with faculty, and peer mentorship.
              </li>
              <li>
                <strong>First-Rank Scholastic Distinction (Summa Cum Laude Equivalent):</strong> Ranked 1st across the Department of Computer Engineering throughout both B.Sc. (19.16/20) and Associate (18.96/20) programs with straight 20.00/20.00 records across fundamental theoretical CS coursework.
              </li>
              <li>
                <strong>Official Teaching Assistantship Distinction:</strong> Formally appointed Teaching Assistant (TA) for Video Game Design and Development under Prof. Toktam Zoghi, validated by the seal of the Office of Academic Affairs.
              </li>
            </ul>
          </section>

          {/* Publications & Working Papers */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Publications &amp; Working Papers
            </h2>

            <div className="space-y-2">
              <div className="text-xs sm:text-sm font-bold text-zinc-950 leading-snug">
                BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis
              </div>
              <div className="text-xs text-zinc-800 font-medium">
                <strong>Reyhane Javidi Alsaadi</strong> (Lead / First &amp; Corresponding Author), Mohammad Reza Samadzadeh
              </div>
              <div className="flex flex-wrap items-center gap-2 text-xs font-mono text-zinc-600">
                <span>Target: Engineering Applications of Artificial Intelligence (Elsevier, EAAI)</span>
                <span>•</span>
                <a
                  href="https://github.com/reyhane-code/BioDINO-Edge"
                  target="_blank"
                  rel="noreferrer"
                  className="text-zinc-950 underline underline-offset-2"
                >
                  Code: github.com/reyhane-code/BioDINO-Edge
                </a>
              </div>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>
                  Proposed a gradient-free cascade architecture adapting frozen vision foundation models for few-shot edge classification without GPU fine-tuning or on-device backpropagation.
                </li>
                <li>
                  Formulated an analytical closed-form Fisher-LDA projection via parameter-free <strong>Ledoit-Wolf covariance shrinkage</strong> on an 896-d multimodal manifold fusing <strong>DINOv2 Small</strong> and <strong>BioCLIP ViT-B/16</strong>, computing boundaries in <strong>0.53 s</strong> on mobile CPU.
                </li>
                <li>
                  Built a joint <strong>Shannon entropy and top-2 margin uncertainty gate</strong> routing routine queries through a <strong>59.78 ms Tier-1 fast path</strong> (~16.7 FPS), reserving the Tier-2 consensus path only for ambiguous queries.
                </li>
                <li>
                  Reached <strong>97.41% &plusmn; 0.71%</strong> 30-episode mean accuracy (peak <strong>98.67%</strong>, macro F1 <strong>98.41%</strong>) with a <strong>0.702%</strong> false-negative rate on 11-class PlantVillage, and <strong>83.61% &plusmn; 11.69%</strong> on in-the-wild PlantDoc.
                </li>
                <li>
                  Profiled on a physical Android testbed (Samsung Galaxy S24 FE / Exynos 2400e), achieving offline execution within a ~22.8 MB base package (~107 MB total model footprint).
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
                <span>Teaching Assistant (TA) — Video Game Design &amp; Interactive Graphics</span>
                <span className="font-mono not-italic font-bold text-zinc-950">Spring 2026 (Feb – Jul 2026)</span>
              </div>
              <p className="text-xs text-zinc-600 font-medium">
                Supervising Faculty: Prof. Toktam Zoghi (Assistant Professor, Dept. of Computer Engineering)
              </p>
              <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
                <li>Formulated practical course assignments and programming laboratory exercises in algorithmic game architecture and graphics rendering.</li>
                <li>Evaluated, tested, and graded student code submissions, providing detailed technical feedback throughout the semester.</li>
                <li>Conducted weekly office hours, tutorial sessions, and debugging workshops to mentor over 40 undergraduate engineering students.</li>
                <li>Defined, supervised, and evaluated final course capstone projects in direct coordination with lead faculty.</li>
                <li><strong>Verification:</strong> Backed by an official university certificate sealed and signed by the Office of Academic Affairs.</li>
              </ul>
            </div>
          </section>

          {/* Engineering Projects */}
          <section className="space-y-4">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Selected Engineering &amp; Web Development Projects
            </h2>

            <div className="space-y-1">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>BioDINO-Edge Mobile Deployment &amp; Edge Benchmarking Testbed</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">PyTorch, ONNX Runtime Mobile, Android NNAPI</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Quantized dual-foundation vision backbones into an INT8 ONNX pipeline and profiled on-device latency across mobile CPU threads and NNAPI delegates, sustaining 59.78 ms fast-path inference on mobile hardware. Built an offline Android demonstration testbed to validate on-device query streaming, input luminance filtering, and confidence-gated two-tier cascade execution without cloud communication.
              </p>
            </div>

            <div className="space-y-1 pt-2 border-t border-zinc-100">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>Full-Stack Academic Portfolio &amp; Interactive Research Platform</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">Next.js 16, TypeScript, React 19, Tailwind CSS</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Architected and deployed a production-grade, fully responsive web application showcasing academic credentials, interactive research visualizers, and verified transcript registries with 100% offline client-side performance. Built modular components with TypeScript and Tailwind CSS; configured automated CI/CD static export deployment pipelines via GitHub Actions (reyhane-code.github.io).
              </p>
            </div>

            <div className="space-y-1 pt-2 border-t border-zinc-100">
              <div className="flex flex-col sm:flex-row sm:items-baseline sm:justify-between text-xs font-bold text-zinc-950">
                <span>Scalable Enterprise Web Services &amp; Microservice Architecture</span>
                <span className="font-mono text-[11px] font-normal text-zinc-600">Node.js / NestJS, PostgreSQL, Redis, REST APIs</span>
              </div>
              <p className="text-xs text-zinc-700 leading-relaxed">
                Designed modular backend services applying strict dependency injection, layered domain architecture, and RESTful APIs. Modeled relational databases and optimized queries with PostgreSQL; integrated Redis for high-throughput caching and request queues.
              </p>
            </div>
          </section>

          {/* Technical Competencies */}
          <section className="space-y-3">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Technical &amp; Research Competencies
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1.5 list-disc list-inside">
              <li>
                <strong>AI &amp; Computer Vision:</strong> PyTorch, TorchVision, Timm, OpenCLIP, Vision Transformers (ViT), Foundation Models (DINOv2, BioCLIP), Few-Shot Learning (Fisher-LDA), Covariance Shrinkage (Ledoit-Wolf), Model Uncertainty Calibration, Scikit-Learn, NumPy, SciPy.
              </li>
              <li>
                <strong>Edge ML Deployment:</strong> ONNX, ONNX Runtime Mobile, Dynamic INT8 Quantization, Edge Latency &amp; PSS Memory Profiling, Hardware Benchmarking (ARM Cortex SoCs).
              </li>
              <li>
                <strong>Web &amp; Full-Stack Development:</strong> Next.js 16 (App Router, Static Export), React 19, TypeScript, JavaScript (ES6+), Tailwind CSS, Node.js, NestJS, Express, PostgreSQL, Redis, RESTful APIs, Responsive UI/UX.
              </li>
              <li>
                <strong>Developer Tools &amp; Workflow:</strong> Git, GitHub Actions (CI/CD), Linux / Bash, LaTeX (Elsevier elsarticle, IEEEtran), Vite, npm/pnpm.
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
                <strong>English:</strong> Professional Working &amp; Academic Proficiency • <strong>IELTS Academic:</strong> In Preparation (Exam date to be scheduled).
              </li>
              <li>
                <strong>Persian (Farsi):</strong> Native Language.
              </li>
            </ul>
          </section>

          {/* Academic Credentials & Verification References */}
          <section className="space-y-2">
            <h2 className="text-xs font-mono font-bold text-zinc-950 uppercase tracking-wider border-b border-zinc-200 pb-1">
              Academic Credentials &amp; Verification References
            </h2>
            <ul className="text-xs text-zinc-700 space-y-1 list-disc list-inside">
              <li>
                <strong>Official Verification Dossier:</strong> Academic transcripts (19.16 B.Sc. &amp; 18.96 A.Sc.), Presidential Commendation Letter, and Teaching Assistantship Certificate are officially translated and available via the academic web dossier (<a href="https://reyhane-code.github.io" className="text-zinc-950 underline underline-offset-2">reyhane-code.github.io</a>).
              </li>
              <li>
                <strong>Academic References:</strong> Letters of recommendation from supervising faculty (Prof. Toktam Zoghi and research collaborators) available upon institutional request.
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
                Page 1 — Education, Honors, Publications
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
