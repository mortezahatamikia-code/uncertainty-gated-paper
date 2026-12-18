"use client";

import React from "react";
import Link from "next/link";
import { IconArrowLeft, IconMail, IconApp, IconShield } from "@/components/Icons";

export default function ResearchOverviewPage() {
  return (
    <main className="min-h-screen pb-24 bg-[#fafaf9] text-zinc-900">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-xs font-mono uppercase tracking-wider text-zinc-500 hover:text-black transition-colors"
        >
          <IconArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Author Portfolio</span>
        </Link>
      </div>

      <section className="pt-8 pb-12 border-b border-zinc-200">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 space-y-5">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded bg-amber-50 border border-amber-200 text-amber-900 text-xs font-mono font-semibold uppercase tracking-wider">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-600" />
            <span>Under Double-Blind Review at Elsevier EAAI • Private Access Only</span>
          </div>

          <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-zinc-950 leading-tight">
            Backpropagation-Free Few-Shot Visual Classification via Multi-Tier Edge Adaptation
          </h1>

          <div className="space-y-1 border-l-2 border-zinc-300 pl-4 text-sm">
            <p className="text-zinc-900 font-semibold">
              Reyhane Javidi Alsaadi (First &amp; Corresponding Author) &bull; Mohammad Reza Samadzadeh
            </p>
            <p className="text-xs text-zinc-500 font-mono">
              Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
            </p>
          </div>

          <div className="p-4 rounded-md bg-zinc-100 border border-zinc-200 text-xs text-zinc-700 leading-relaxed flex items-start space-x-3">
            <IconShield className="w-4 h-4 text-zinc-700 shrink-0 mt-0.5" />
            <p>
              <strong>Double-Anonymized Review Notice:</strong> To preserve strict compliance with double-anonymized peer review, the exact submission title, system identifier, figures, quantitative benchmark tables, and public source repositories are withheld from public indexing. A confidential copy of the working manuscript is available privately for graduate admissions committees and prospective faculty advisors.
            </p>
          </div>

          <div className="flex flex-wrap gap-3 pt-2">
            <a
              href="mailto:reyhane.code@gmail.com?subject=Confidential%20Manuscript%20Request&body=Dear%20Reyhane,%0A%0AI%20would%20like%20to%20request%20a%20confidential%20copy%20of%20your%20submitted%20manuscript%20for%20graduate%20admissions%20evaluation.%0A%0ABest%20regards,"
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-md bg-black text-white font-mono text-xs uppercase tracking-wider font-semibold hover:bg-zinc-800 shadow-xs transition-colors"
            >
              <IconMail className="w-4 h-4" />
              <span>Request Confidential Manuscript</span>
            </a>

            <Link
              href="/projects/edge-vision-android/"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
            >
              <IconApp className="w-4 h-4 text-zinc-600" />
              <span>Android Edge Engineering</span>
            </Link>
          </div>
        </div>
      </section>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
        <div className="space-y-1">
          <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">
            [ TECHNICAL SCOPE ]
          </span>
          <h2 className="text-2xl font-black text-zinc-950 tracking-tight">
            Core Contributions &amp; Methods
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-zinc-700">
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
            <h3 className="font-bold text-zinc-950 text-sm font-mono">1. Frozen Dual-Backbone Representation</h3>
            <p className="leading-relaxed">
              Combines frozen self-supervised visual patch features with contrastive vision–language representations in split discriminant heads without GPU fine-tuning or on-device backpropagation.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
            <h3 className="font-bold text-zinc-950 text-sm font-mono">2. Closed-Form Covariance Adaptation</h3>
            <p className="leading-relaxed">
              Addresses small-sample within-class covariance singularity using analytical shrinkage estimation and closed-form linear-system solving directly on mobile CPU hardware.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
            <h3 className="font-bold text-zinc-950 text-sm font-mono">3. Asymmetric Safety-Gated Cascade</h3>
            <p className="leading-relaxed">
              Couples calibrated Tier-1 probabilities, Bayesian false-negative cost weighting, and Shannon uncertainty gating to exit confident detections early while escalating uncertain cases.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2 shadow-xs">
            <h3 className="font-bold text-zinc-950 text-sm font-mono">4. Offline Mobile Deployment</h3>
            <p className="leading-relaxed">
              Implemented in Kotlin with static INT8 quantized ONNX models on ARM64 mobile CPUs, evaluated under controlled, in-the-wild, quantization, and thermal-soak protocols.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
