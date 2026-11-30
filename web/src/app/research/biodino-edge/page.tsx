"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  IconPaper,
  IconApp,
  IconGithub,
  IconCpu,
  IconLeaf,
  IconShield,
  IconCopy,
  IconCheck,
  IconArrowLeft,
  IconMail,
  IconExternal,
} from "@/components/Icons";

export default function BioDinoEdgePaperPage() {
  const [copiedBibtex, setCopiedBibtex] = useState(false);
  const [activeLightbox, setActiveLightbox] = useState<{
    src: string;
    alt: string;
    caption: string;
  } | null>(null);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setActiveLightbox(null);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const bibtexCode = `@article{alsaadi2026biodino,
  title={BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis},
  author={Alsaadi, Reyhane Javidi and Samadzadeh, Mohammad Reza},
  journal={Engineering Applications of Artificial Intelligence},
  year={2026},
  publisher={Elsevier},
  note={Working paper draft available upon request}
}`;

  const handleCopyBibtex = () => {
    navigator.clipboard.writeText(bibtexCode);
    setCopiedBibtex(true);
    setTimeout(() => setCopiedBibtex(false), 2000);
  };

  return (
    <main className="min-h-screen pb-24 bg-[#fafaf9] text-zinc-900">
      {/* Breadcrumb Navigation */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-xs font-mono uppercase tracking-wider text-zinc-500 hover:text-black transition-colors"
        >
          <IconArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Author Portfolio</span>
        </Link>
      </div>

      {/* PAPER HEADER / HERO */}
      <section className="pt-8 pb-14 border-b border-zinc-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded bg-zinc-100 border border-zinc-200 text-zinc-800 text-xs font-mono font-semibold tracking-wider uppercase">
            <span className="w-1.5 h-1.5 rounded-full bg-[#0F5073]" />
            <span>Target: Elsevier EAAI • Gradient-Free Edge AI</span>
          </div>

          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight text-zinc-950 leading-tight">
            BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis
          </h1>

          {/* Authors & Affiliation */}
          <div className="space-y-2 pt-2 border-l-2 border-zinc-300 pl-4">
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-base text-zinc-900">
              <span className="font-bold underline decoration-zinc-300 underline-offset-4">
                Reyhane Javidi Alsaadi*
              </span>
              <span className="text-zinc-400">•</span>
              <span className="font-medium text-zinc-700">Mohammad Reza Samadzadeh</span>
            </div>
            <p className="text-xs text-zinc-600 font-mono">
              Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
            </p>
            <p className="text-xs text-zinc-500 font-mono">
              *First &amp; Corresponding Author:{" "}
              <a href="mailto:reyhane.code@gmail.com" className="hover:text-black hover:underline">
                reyhane.code@gmail.com
              </a>
            </p>
          </div>

          {/* Action Links */}
          <div className="flex flex-wrap items-center gap-3 pt-3">
            <a
              href="mailto:reyhane.code@gmail.com?subject=BioDINO-Edge%20Manuscript%20Request&body=Dear%20Reyhane,%0A%0AI%20would%20like%20to%20request%20a%20copy%20of%20the%20BioDINO-Edge%20working%20manuscript...%0A%0ABest%20regards,"
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-md bg-black text-white font-mono text-xs uppercase tracking-wider font-semibold hover:bg-zinc-800 shadow-xs transition-colors"
            >
              <IconMail className="w-4 h-4" />
              <span>Request Manuscript Draft</span>
            </a>

            <Link
              href="/projects/biodino-edge-android/"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
            >
              <IconApp className="w-4 h-4 text-zinc-600" />
              <span>Android Edge Testbed</span>
            </Link>

            <a
              href="https://github.com/reyhane-code/BioDINO-Edge"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
            >
              <IconGithub className="w-4 h-4 text-zinc-600" />
              <span>Code &amp; Artifacts</span>
            </a>

            <a
              href="#bibtex"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
            >
              <IconCopy className="w-4 h-4 text-zinc-500" />
              <span>Cite BibTeX</span>
            </a>
          </div>

          {/* KEY PERFORMANCE METRICS DASHBOARD (From Paper) */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 pt-6">
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-zinc-950 font-mono">97.41%</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">PV Accuracy (11-Cls)</div>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-[#0F5073] font-mono">84.94%</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">PlantDoc 5-Way SOTA</div>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-zinc-950 font-mono">0.79%</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">False-Negative Rate</div>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-zinc-950 font-mono">59.78 ms</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">Tier-1 Fast Path</div>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-zinc-950 font-mono">0.53 s</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">CPU Adaptation</div>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 shadow-xs text-left">
              <div className="text-2xl font-black text-zinc-950 font-mono">22.8 MB</div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mt-1">Standalone Base APK</div>
            </div>
          </div>
        </div>
      </section>

      {/* PAPER BODY CONTENT */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-16">

        {/* 1. ABSTRACT & HIGHLIGHTS */}
        <section id="abstract" className="space-y-6">
          <div className="space-y-1">
            <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 01 / ABSTRACT &amp; HIGHLIGHTS ]</span>
            <h2 className="text-2xl font-black text-zinc-950 tracking-tight">Executive Summary</h2>
          </div>
          
          <div className="p-6 rounded-md bg-white border border-zinc-200 text-zinc-800 text-sm leading-relaxed space-y-4 shadow-xs">
            <p>
              Deploying few-shot plant disease diagnosis at the edge is constrained by scarce labeled samples, cluttered field backgrounds, and edge processors that cannot support iterative backpropagation. We present <strong>BioDINO-Edge</strong>, a gradient-free diagnostic framework that adapts frozen vision foundation models directly on device without network connectivity. Instead of fine-tuning backbones, it combines spatial lesion-contour features with organismal vision-language taxonomic embeddings in an 896-dimensional space.
            </p>
            <p>
              To isolate subtle foliar lesions from shared vegetative backgrounds under limited reference samples, BioDINO-Edge derives regularized Fisher linear discriminant projections via analytical Ledoit–Wolf covariance shrinkage. This closed-form formulation solves one-time algebraic parameter adaptation across novel pathologies in <strong>0.53 s</strong> on an edge processor without gradient computation.
            </p>
            <p>
              At inference, an uncertainty gate combining normalized Shannon entropy and top-2 margin routes routine foliage through a <strong>59.78 ms</strong> Tier-1 fast path (≈16.7 FPS), escalating ambiguous queries to a <strong>164.52 ms</strong> multimodal Tier-2 that transductively recalibrates projections using high-confidence predictions.
            </p>
          </div>

          {/* Research Highlights Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 pt-2">
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">01 • Dual Foundation Manifold</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Fuses frozen self-supervised spatial patch encoders with phylogenetic vision-language priors without backpropagation.
              </p>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">02 • Closed-Form Adaptation</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Computes well-conditioned discriminant boundaries in 0.53 s on mobile CPU via analytical Ledoit-Wolf shrinkage.
              </p>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">03 • Uncertainty-Gated Cascade</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Shannon entropy + top-2 margin gate routes routine foliage through a ~60 ms fast path, reserving deep consensus for ambiguous lesions.
              </p>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">04 • SOTA Diagnostic Accuracy</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Achieves 97.41% accuracy on PlantVillage with a 0.79% false-negative rate, and 84.94% on in-the-wild PlantDoc field imagery.
              </p>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">05 • 100% Offline Edge Testbed</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Fully deployed as a standalone Android app with 107.3 MB total INT8 ONNX binaries, verified on Samsung Galaxy S24 FE.
              </p>
            </div>
            <div className="p-4 rounded-md bg-white border border-zinc-200 space-y-1.5 shadow-xs">
              <span className="font-mono text-xs font-bold text-[#0F5073]">06 • Reproducible Benchmarking</span>
              <p className="text-xs text-zinc-600 leading-relaxed">
                Rigorous evaluation across 30 Monte Carlo episodes, paired t-tests, and physical handset profiling under thermal steady-state.
              </p>
            </div>
          </div>
        </section>

        {/* 2. ARCHITECTURE OVERVIEW */}
        <section id="architecture" className="space-y-6">
          <div className="space-y-1">
            <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 02 / SYSTEM ARCHITECTURE ]</span>
            <h2 className="text-2xl font-black text-zinc-950 tracking-tight">Two-Tier Diagnostic Cascade &amp; Offline Adaptation</h2>
            <p className="text-xs text-zinc-500 font-mono">
              Offline analytical support calibration followed by online dual-tier adaptive edge inference
            </p>
          </div>

          <div
            onClick={() =>
              setActiveLightbox({
                src: "/figures/fig_architecture.png",
                alt: "BioDINO-Edge Architecture Diagram",
                caption:
                  "Figure 1: Complete workflow of BioDINO-Edge. Left: Offline analytical parameter adaptation computing Ledoit-Wolf Fisher projections in 0.53 s. Right: Real-time on-device cascaded inference with predictive Shannon uncertainty gating.",
              })
            }
            className="group cursor-zoom-in relative rounded-md overflow-hidden border border-zinc-200 bg-white p-3 shadow-xs hover:border-black transition-colors"
          >
            <div className="absolute top-5 right-5 z-10 px-2.5 py-1 rounded bg-black text-white text-xs opacity-0 group-hover:opacity-100 transition-opacity font-mono">
              🔍 Inspect High-Res
            </div>
            <img
              src="/figures/fig_architecture.png"
              alt="BioDINO-Edge Architecture Diagram"
              className="w-full rounded border border-zinc-200 bg-zinc-50 object-contain group-hover:scale-[1.005] transition-transform duration-300"
            />
            <p className="text-xs text-zinc-600 p-3 text-center border-t border-zinc-100 mt-2">
              <strong className="text-zinc-900">Figure 1:</strong> BioDINO-Edge cascaded pipeline. 
              <strong> Tier-1 (59.78 ms):</strong> Visual backbone extracts patch tokens for rapid triage. 
              <strong> Uncertainty Gate (&tau;=0.35):</strong> Evaluates confidence; routine samples exit immediately. 
              <strong> Tier-2 (164.52 ms):</strong> Escalates ambiguous queries for multimodal recalibration.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-zinc-700">
            <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
              <h3 className="font-bold text-zinc-950 text-sm font-mono">1. Dual-Foundation Latent Manifold</h3>
              <p className="leading-relaxed">
                Fuses 384-d fine-grained spatial lesion patch representations with 512-d phylogenetic vision-language embeddings into a unified 896-d space, capturing both local necrotic geometry and botanical semantics.
              </p>
            </div>

            <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
              <h3 className="font-bold text-zinc-950 text-sm font-mono">2. Analytical Covariance Regularization</h3>
              <p className="leading-relaxed">
                In the few-shot regime where feature dimensions exceed sample count, parameter-free Ledoit-Wolf shrinkage computes well-conditioned Fisher discriminant projections in 0.53 s on mobile CPU without backpropagation.
              </p>
            </div>

            <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
              <h3 className="font-bold text-zinc-950 text-sm font-mono">3. Predictive Shannon Margin Gating</h3>
              <p className="leading-relaxed">
                Evaluates prediction entropy and top-2 margin. Confident routine foliage bypasses the heavier vision-language model, achieving 99.69% accuracy on fast-path queries while cutting power and latency.
              </p>
            </div>

            <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
              <h3 className="font-bold text-zinc-950 text-sm font-mono">4. Transductive Test-Time Recalibration</h3>
              <p className="leading-relaxed">
                When encountering field-shift conditions or ambiguous lesions, high-confidence query pseudo-labels dynamically adapt class centroids in closed form without gradient computation or weight updates.
              </p>
            </div>
          </div>
        </section>

        {/* 3. BENCHMARK RESULTS TABLES */}
        <section id="benchmarks" className="space-y-6">
          <div className="space-y-1">
            <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 03 / EXPERIMENTAL EVALUATION ]</span>
            <h2 className="text-2xl font-black text-zinc-950 tracking-tight">Comparative Benchmark Evaluations</h2>
            <p className="text-xs text-zinc-500 font-mono">
              Controlled evaluation across PlantVillage (11 novel classes) and in-the-wild PlantDoc field imagery
            </p>
          </div>

          {/* Table 1: PlantVillage Controlled Few-Shot Comparison */}
          <div className="rounded-md border border-zinc-200 overflow-hidden bg-white shadow-xs">
            <div className="p-4 bg-zinc-50 border-b border-zinc-200 flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-mono font-bold text-zinc-950 text-xs uppercase tracking-wider">
                Table 1: Controlled Comparison on PlantVillage (Identical Splits &amp; Seeds)
              </h3>
              <span className="text-[10px] font-mono text-zinc-500 uppercase">30-Episode Mean ± Std</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-zinc-100 text-zinc-700 font-mono border-b border-zinc-200 uppercase tracking-wider text-[11px]">
                  <tr>
                    <th className="p-3">Method / Architecture</th>
                    <th className="p-3">5-Way 1-Shot (%)</th>
                    <th className="p-3">5-Way 5-Shot (%)</th>
                    <th className="p-3">11-Class 5-Shot (%)</th>
                    <th className="p-3">Macro F1 (%)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-200 text-zinc-800">
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 text-zinc-600">Zero-Shot BioCLIP (Stevens et al.)</td>
                    <td className="p-3 font-mono">38.89 ± 12.78</td>
                    <td className="p-3 font-mono">38.86 ± 12.79</td>
                    <td className="p-3 font-mono">19.18 ± 0.02</td>
                    <td className="p-3 font-mono">18.49</td>
                  </tr>
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 text-zinc-600">Tip-Adapter (Zhang et al.)</td>
                    <td className="p-3 font-mono">45.15 ± 13.42</td>
                    <td className="p-3 font-mono">68.63 ± 12.80</td>
                    <td className="p-3 font-mono">49.97 ± 1.62</td>
                    <td className="p-3 font-mono">46.54</td>
                  </tr>
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 text-zinc-600">Prototypical Networks (Snell et al.)</td>
                    <td className="p-3 font-mono">88.44 ± 9.13</td>
                    <td className="p-3 font-mono">97.45 ± 2.03</td>
                    <td className="p-3 font-mono">93.28 ± 1.24</td>
                    <td className="p-3 font-mono">92.47</td>
                  </tr>
                  <tr className="hover:bg-zinc-50/50 font-medium">
                    <td className="p-3 text-zinc-800">BioDINO-Edge (Inductive, ours)</td>
                    <td className="p-3 font-mono">88.45 ± 9.12</td>
                    <td className="p-3 font-mono">97.96 ± 1.85</td>
                    <td className="p-3 font-mono">95.08 ± 1.27</td>
                    <td className="p-3 font-mono">94.51</td>
                  </tr>
                  <tr className="bg-[#0F5073]/5 font-bold text-zinc-950 border-t-2 border-[#0F5073]">
                    <td className="p-3 flex items-center space-x-2">
                      <span className="w-1.5 h-1.5 rounded-full bg-[#0F5073]" />
                      <span>BioDINO-Edge (Transductive, ours)</span>
                    </td>
                    <td className="p-3 font-mono text-[#0F5073]">93.42 ± 6.83</td>
                    <td className="p-3 font-mono text-[#0F5073]">98.77 ± 1.68</td>
                    <td className="p-3 font-mono text-[#0F5073]">97.41 ± 0.71</td>
                    <td className="p-3 font-mono text-[#0F5073]">97.09</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* Table 2: PlantDoc In-the-Wild Field Evaluation */}
          <div className="rounded-md border border-zinc-200 overflow-hidden bg-white shadow-xs">
            <div className="p-4 bg-zinc-50 border-b border-zinc-200 flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-mono font-bold text-zinc-950 text-xs uppercase tracking-wider">
                Table 2: In-the-Wild Field Evaluation on PlantDoc
              </h3>
              <span className="text-[10px] font-mono text-zinc-500 uppercase">Severe Background Clutter &amp; Lighting Shifts</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-zinc-100 text-zinc-700 font-mono border-b border-zinc-200 uppercase tracking-wider text-[11px]">
                  <tr>
                    <th className="p-3">Evaluation Regime</th>
                    <th className="p-3">Classes</th>
                    <th className="p-3">LaplacianShot (%)</th>
                    <th className="p-3">BioDINO-Edge (%)</th>
                    <th className="p-3">Delta Gain</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-200 text-zinc-800">
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 font-medium">5-Way 5-Shot Episodic (50 episodes)</td>
                    <td className="p-3 font-mono">5</td>
                    <td className="p-3 font-mono text-zinc-600">65.73</td>
                    <td className="p-3 font-mono font-bold text-[#0F5073]">84.94 ± 11.15</td>
                    <td className="p-3 font-mono text-emerald-600 font-bold">+19.21 pp</td>
                  </tr>
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 font-medium">All-Class Stress Test (252 field queries)</td>
                    <td className="p-3 font-mono">27</td>
                    <td className="p-3 font-mono text-zinc-600">30.56</td>
                    <td className="p-3 font-mono font-bold text-[#0F5073]">52.38</td>
                    <td className="p-3 font-mono text-emerald-600 font-bold">+21.82 pp</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          {/* Table 3: On-Device Hardware Breakdown */}
          <div className="rounded-md border border-zinc-200 overflow-hidden bg-white shadow-xs">
            <div className="p-4 bg-zinc-50 border-b border-zinc-200 flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-mono font-bold text-zinc-950 text-xs uppercase tracking-wider">
                Table 3: On-Device Hardware Profile (Samsung Galaxy S24 FE / Exynos 2400e)
              </h3>
              <span className="text-[10px] font-mono text-zinc-500 uppercase">INT8 ONNX Runtime Mobile • 100 Test Iterations</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-zinc-100 text-zinc-700 font-mono border-b border-zinc-200 uppercase tracking-wider text-[11px]">
                  <tr>
                    <th className="p-3">Pipeline Execution Stage</th>
                    <th className="p-3">Traffic Ratio (%)</th>
                    <th className="p-3">Accuracy (%)</th>
                    <th className="p-3">False-Negative (%)</th>
                    <th className="p-3">Latency (ms)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-zinc-200 text-zinc-800">
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 font-medium">Tier-1 Fast Path (Accepted queries)</td>
                    <td className="p-3 font-mono">14.02 ± 2.25</td>
                    <td className="p-3 font-mono font-bold text-emerald-700">99.69 ± 0.41</td>
                    <td className="p-3 font-mono">0.25 ± 0.52</td>
                    <td className="p-3 font-mono font-bold">59.78 ms</td>
                  </tr>
                  <tr className="hover:bg-zinc-50/50">
                    <td className="p-3 font-medium">Tier-2 Escalated Path (Ambiguous queries)</td>
                    <td className="p-3 font-mono">85.98 ± 2.25</td>
                    <td className="p-3 font-mono">96.98 ± 0.83</td>
                    <td className="p-3 font-mono">0.87 ± 0.39</td>
                    <td className="p-3 font-mono">164.52 ms</td>
                  </tr>
                  <tr className="bg-zinc-50 font-bold text-zinc-950">
                    <td className="p-3">Cascaded Streaming Average (Overall System)</td>
                    <td className="p-3 font-mono">100.00</td>
                    <td className="p-3 font-mono">97.36 ± 0.72</td>
                    <td className="p-3 font-mono text-[#0F5073]">0.79 ± 0.36</td>
                    <td className="p-3 font-mono text-[#0F5073]">149.84 ms (≈6.7 FPS)</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* 4. BIBTEX CITATION */}
        <section id="bibtex" className="space-y-4">
          <div className="space-y-1">
            <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 04 / CITATION ]</span>
            <div className="flex items-center justify-between">
              <h2 className="text-2xl font-black text-zinc-950 tracking-tight">BibTeX Citation</h2>
              <button
                onClick={handleCopyBibtex}
                className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded bg-zinc-100 hover:bg-black hover:text-white text-zinc-800 text-xs font-mono font-semibold transition-colors"
              >
                {copiedBibtex ? <IconCheck className="w-3.5 h-3.5 text-emerald-600" /> : <IconCopy className="w-3.5 h-3.5" />}
                <span>{copiedBibtex ? "Copied" : "Copy BibTeX"}</span>
              </button>
            </div>
          </div>

          <div className="p-4 rounded-md bg-zinc-950 text-zinc-100 font-mono text-xs overflow-x-auto border border-zinc-800 shadow-inner">
            <pre className="leading-relaxed">{bibtexCode}</pre>
          </div>
        </section>

      </div>

      {/* LIGHTBOX MODAL */}
      {activeLightbox && (
        <div
          onClick={() => setActiveLightbox(null)}
          className="fixed inset-0 z-50 bg-black/80 backdrop-blur-xs flex items-center justify-center p-4 sm:p-6"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="max-w-4xl w-full bg-white rounded-lg p-4 sm:p-6 space-y-4 shadow-2xl overflow-hidden max-h-[90vh] flex flex-col"
          >
            <div className="flex items-center justify-between pb-2 border-b border-zinc-200">
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-zinc-700">
                Figure Inspection
              </span>
              <button
                onClick={() => setActiveLightbox(null)}
                className="p-1 rounded text-zinc-500 hover:text-black font-mono text-sm"
              >
                ✕ Close
              </button>
            </div>
            <div className="flex-1 overflow-auto flex items-center justify-center">
              <img
                src={activeLightbox.src}
                alt={activeLightbox.alt}
                className="max-h-[70vh] w-auto object-contain rounded"
              />
            </div>
            <p className="text-xs text-zinc-600 pt-2 border-t border-zinc-100">
              {activeLightbox.caption}
            </p>
          </div>
        </div>
      )}
    </main>
  );
}
