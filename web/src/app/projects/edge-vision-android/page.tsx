"use client";

import React from "react";
import Link from "next/link";
import {
  IconPaper,
  IconCpu,
  IconLeaf,
  IconShield,
  IconArrowLeft,
  IconMail,
  IconApp,
} from "@/components/Icons";

export default function EdgeAndroidOverviewPage() {
  return (
    <main className="min-h-screen pb-24 bg-[#fafaf9] text-zinc-900">
      {/* Breadcrumb */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-xs font-mono uppercase tracking-wider text-zinc-500 hover:text-black transition-colors"
        >
          <IconArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Author CV &amp; Portfolio</span>
        </Link>
      </div>

      {/* HERO SECTION */}
      <section className="pt-8 pb-12 border-b border-zinc-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded bg-zinc-100 border border-zinc-200 text-zinc-800 text-xs font-mono font-semibold tracking-wider uppercase">
            <span className="w-1.5 h-1.5 rounded-full bg-[#0F5073]" />
            <span>Android Edge Engineering &bull; 100% Offline ONNX Runtime</span>
          </div>

          <div className="space-y-2">
            <h1 className="text-3xl sm:text-4xl font-black tracking-tight text-zinc-950 leading-tight">
              Offline Few-Shot Edge Vision — Android Inference Client
            </h1>
            <p className="text-base text-zinc-700 font-medium max-w-2xl">
              Native Kotlin implementation executing static INT8 quantized ONNX vision models directly on ARM64 mobile CPUs without cloud connectivity.
            </p>
          </div>

          <div className="p-4 rounded-md bg-zinc-100 border border-zinc-200 text-xs text-zinc-700 leading-relaxed max-w-3xl">
            <strong>Peer-Review Compliance Notice:</strong> Public source repository links, release APK downloads, and manuscript-specific metrics are withheld during double-anonymized peer review. Code and build artifacts are available privately upon request for academic or technical evaluation.
          </div>

          <div className="flex flex-wrap gap-3 pt-1">
            <a
              href="mailto:reyhane.code@gmail.com?subject=Android%20Edge%20Demo%20Code%20Request&body=Dear%20Reyhane,%0A%0AI%20would%20like%20to%20request%20private%20access%20to%20your%20offline%20Android%20edge%20vision%20implementation.%0A%0ABest%20regards,"
              className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-md bg-black text-white font-mono text-xs uppercase tracking-wider font-semibold hover:bg-zinc-800 shadow-xs transition-colors"
            >
              <IconMail className="w-4 h-4" />
              <span>Request Private Repo / APK</span>
            </a>

            <Link
              href="/research/edge-vision/"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
            >
              <IconPaper className="w-4 h-4 text-zinc-600" />
              <span>Research Overview</span>
            </Link>
          </div>
        </div>
      </section>

      {/* CORE CAPABILITIES */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-14 space-y-10">
        <div className="space-y-1">
          <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">
            [ MOBILE ARCHITECTURE ]
          </span>
          <h2 className="text-2xl font-black text-zinc-950 tracking-tight">
            Core Engineering &amp; Optimization Modules
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2.5 shadow-xs">
            <div className="w-9 h-9 rounded bg-zinc-100 flex items-center justify-center">
              <IconApp className="w-4 h-4 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">1. CameraX &amp; Direct-Buffer Tensors</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Uses preallocated direct ByteBuffers for 224&times;224 image normalization to avoid JVM garbage-collector pauses during live scouting.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2.5 shadow-xs">
            <div className="w-9 h-9 rounded bg-zinc-100 flex items-center justify-center">
              <IconShield className="w-4 h-4 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">2. 3-Layer Quality Guard</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Screens incoming frames for low luminance, non-target scenes, and Laplacian focus blur prior to escalating inference.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2.5 shadow-xs">
            <div className="w-9 h-9 rounded bg-zinc-100 flex items-center justify-center">
              <IconCpu className="w-4 h-4 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">3. Static INT8 CPU Runtime</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Runs ONNX Runtime Mobile CPUExecutionProvider across 4 intra-op threads with modular two-tier model loading for compact storage.
            </p>
          </div>

          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-2.5 shadow-xs">
            <div className="w-9 h-9 rounded bg-zinc-100 flex items-center justify-center">
              <IconLeaf className="w-4 h-4 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">4. In-Field 5-Shot Enrollment</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Registers new categories directly on device from a few labeled photos via closed-form linear-algebra solving.
            </p>
          </div>
        </div>
      </section>
    </main>
  );
}
