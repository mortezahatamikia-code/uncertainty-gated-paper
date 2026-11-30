"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  IconApp,
  IconPaper,
  IconDownload,
  IconExternal,
  IconGithub,
  IconCpu,
  IconLeaf,
  IconShield,
  IconCheck,
  IconSparkles,
  IconArrowLeft,
  IconCopy,
} from "@/components/Icons";

export default function BioDinoEdgeAndroidPage() {
  const [copiedCmd, setCopiedCmd] = useState<string | null>(null);

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedCmd(id);
    setTimeout(() => setCopiedCmd(null), 2000);
  };

  return (
    <main className="min-h-screen pb-24 bg-[#fafaf9] text-zinc-900">
      {/* Breadcrumb & Navigation */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-xs font-mono uppercase tracking-wider text-zinc-500 hover:text-black transition-colors"
        >
          <IconArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Author CV &amp; Portfolio</span>
        </Link>
      </div>

      {/* HERO SECTION */}
      <section className="pt-8 pb-16 border-b border-zinc-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
            
            {/* Left Column: Product Info */}
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center space-x-2 px-3 py-1 rounded bg-zinc-100 border border-zinc-200 text-zinc-800 text-xs font-mono font-semibold tracking-wider uppercase">
                <span className="w-1.5 h-1.5 rounded-full bg-[#0F5073]" />
                <span>Open-Source Android App • 100% Offline Edge ML Testbed</span>
              </div>

              <div className="space-y-3">
                <h1 className="text-4xl sm:text-5xl font-black tracking-tight text-zinc-950 leading-tight">
                  BioDINO-Edge{" "}
                  <span className="underline decoration-[#0F5073] decoration-4 underline-offset-8">
                    Mobile
                  </span>
                </h1>
                <p className="text-lg text-zinc-700 font-medium">
                  On-Device Few-Shot Foliar Diagnostics for Precision Agriculture
                </p>
              </div>

              <p className="text-sm text-zinc-700 leading-relaxed max-w-xl">
                A native Android deployment translating the <strong>BioDINO-Edge vision foundation model</strong> into an interactive on-device field scanner. Runs 100% offline without network connectivity or cloud servers, featuring a <strong>zero-GC direct memory pipeline</strong>, <strong>INT8 ONNX Runtime Mobile execution</strong>, and a <strong>3-layer input validation gate</strong> against dark lenses and non-foliar scenes.
              </p>

              {/* Action Buttons */}
              <div className="flex flex-wrap gap-3 pt-2">
                <a
                  href="https://github.com/reyhane-code/BioDINO-Edge-android"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-md bg-black text-white font-mono text-xs uppercase tracking-wider font-semibold hover:bg-zinc-800 shadow-xs transition-colors"
                >
                  <IconGithub className="w-4 h-4" />
                  <span>GitHub Repository</span>
                </a>

                <a
                  href="/biodino-edge-v1.0.0.apk"
                  download="biodino-edge-v1.0.0.apk"
                  className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
                >
                  <IconDownload className="w-4 h-4 text-zinc-600" />
                  <span>Download APK (Release - 22.8 MB)</span>
                </a>

                <Link
                  href="/research/biodino-edge/"
                  className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-md bg-white text-zinc-900 font-mono text-xs uppercase tracking-wider font-medium hover:bg-zinc-100 border border-zinc-300 shadow-xs transition-colors"
                >
                  <IconPaper className="w-4 h-4 text-zinc-600" />
                  <span>Research Paper Overview</span>
                </Link>
              </div>

              {/* Specs Pills */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-4 border-t border-zinc-200 max-w-xl">
                <div className="p-3 rounded-md bg-white border border-zinc-200 shadow-xs">
                  <div className="text-lg font-black text-zinc-950 font-mono">22.8 MB</div>
                  <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">Base APK Size</div>
                </div>
                <div className="p-3 rounded-md bg-white border border-zinc-200 shadow-xs">
                  <div className="text-lg font-black text-zinc-950 font-mono">59.8 ms</div>
                  <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">Tier-1 Latency</div>
                </div>
                <div className="p-3 rounded-md bg-white border border-zinc-200 shadow-xs">
                  <div className="text-lg font-black text-zinc-950 font-mono">0.53 s</div>
                  <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">CPU Adaptation</div>
                </div>
                <div className="p-3 rounded-md bg-white border border-zinc-200 shadow-xs">
                  <div className="text-lg font-black text-[#0F5073] font-mono">100% Offline</div>
                  <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500">Zero Cloud Call</div>
                </div>
              </div>
            </div>

            {/* Right Column: Interactive Phone Mockup Frame */}
            <div className="lg:col-span-5 flex justify-center">
              <div className="relative w-72 sm:w-80 rounded-[40px] p-3.5 bg-zinc-950 shadow-xl border border-zinc-300">
                {/* Speaker Grill & Dynamic Island Notch */}
                <div className="absolute top-6 left-1/2 -translate-x-1/2 w-28 h-5 bg-black rounded-full flex items-center justify-center space-x-2 z-20">
                  <div className="w-2.5 h-2.5 rounded-full bg-zinc-900 border border-zinc-800" />
                  <div className="w-10 h-1 rounded-full bg-zinc-900" />
                </div>

                {/* Screen Content Container */}
                <div className="relative w-full aspect-[9/19] rounded-[32px] overflow-hidden bg-zinc-900 border border-zinc-800 flex flex-col justify-between p-4 pt-10 text-white">
                  
                  {/* Top Header Mockup */}
                  <div className="flex items-center justify-between z-10">
                    <div className="flex items-center space-x-1.5">
                      <div className="w-2 h-2 rounded-full bg-emerald-500" />
                      <span className="text-[11px] font-mono font-bold tracking-wider text-zinc-100 uppercase">BioDINO EDGE</span>
                    </div>
                    <div className="flex items-center space-x-1.5 text-[10px] font-mono text-zinc-300 bg-zinc-800 px-2 py-0.5 rounded border border-zinc-700">
                      <span>CPU INT8</span>
                      <span className="text-emerald-400">59.8 ms</span>
                    </div>
                  </div>

                  {/* Camera Reticle & Target Mockup */}
                  <div className="relative my-auto flex flex-col items-center justify-center">
                    <div className="relative w-44 h-44 rounded-2xl border border-zinc-600 flex items-center justify-center bg-black/40">
                      {/* Scanning Reticle Line */}
                      <div className="absolute w-full h-0.5 bg-gradient-to-r from-transparent via-cyan-400 to-transparent shadow-[0_0_8px_#06b6d4]" />
                      
                      {/* Center Focus Reticle */}
                      <div className="w-12 h-12 rounded-full border border-dashed border-zinc-400 flex items-center justify-center text-[10px] font-mono text-white">
                        98%
                      </div>

                      {/* Corner Brackets */}
                      <div className="absolute top-2 left-2 w-3 h-3 border-t-2 border-l-2 border-white" />
                      <div className="absolute top-2 right-2 w-3 h-3 border-t-2 border-r-2 border-white" />
                      <div className="absolute bottom-2 left-2 w-3 h-3 border-b-2 border-l-2 border-white" />
                      <div className="absolute bottom-2 right-2 w-3 h-3 border-b-2 border-r-2 border-white" />
                    </div>

                    <div className="mt-3 px-3 py-1 rounded bg-black/80 text-white border border-zinc-700 text-[10px] font-mono uppercase tracking-wider">
                      FOLIAGE LOCKED • Tomato Early Blight
                    </div>
                  </div>

                  {/* Bottom Diagnostic Card Mockup */}
                  <div className="p-3.5 rounded-xl bg-zinc-950/95 border border-zinc-800 space-y-2 z-10 shadow-lg">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-white flex items-center space-x-1.5 font-mono">
                        <span>🌿 Early Blight (Alternaria solani)</span>
                      </span>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#0F5073] text-white font-bold">
                        CONFIRMED
                      </span>
                    </div>
                    <p className="text-[10px] text-zinc-400 line-clamp-2">
                      Concentric target-like lesion rings identified on lower leaves. Recommended agronomic copper hydroxide fungicide application.
                    </p>
                    <div className="pt-1 flex items-center justify-between text-[9px] font-mono text-zinc-400 border-t border-zinc-800">
                      <span>Confidence: 98.6%</span>
                      <span>Latency: 59.8 ms (Tier-1)</span>
                    </div>
                  </div>

                </div>
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* CORE MOBILE CAPABILITIES */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-12 border-b border-zinc-200">
        <div className="space-y-1">
          <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 01 / APPLICATION CAPABILITIES ]</span>
          <h2 className="text-3xl font-black text-zinc-950 tracking-tight">On-Device Edge Architecture &amp; Field Capabilities</h2>
          <p className="text-xs text-zinc-500 font-mono">
            Designed for harsh sunlight and network-isolated farm environments with zero battery-draining cloud reliance
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          
          {/* Card 1: Viewfinder */}
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs hover:border-black transition-colors">
            <div className="w-10 h-10 rounded bg-zinc-100 flex items-center justify-center">
              <IconApp className="w-5 h-5 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">1. Real-Time CameraX Pipeline</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              640×640 continuous frame feed with exponential moving average (EMA) score stabilization, preventing visual flicker and stabilizing mobile hand jitter.
            </p>
            <div className="text-[11px] font-mono text-zinc-500 pt-1 border-t border-zinc-100">
              Throughput: &gt;55 FPS viewfinder
            </div>
          </div>

          {/* Card 2: 3-Layer Gate */}
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs hover:border-black transition-colors">
            <div className="w-10 h-10 rounded bg-zinc-100 flex items-center justify-center">
              <IconShield className="w-5 h-5 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">2. 3-Layer Security Gate</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Rejects dark frames (&lt;22 lux), over-exposed glare, and non-foliar objects before running inference, saving precious mobile CPU battery.
            </p>
            <div className="text-[11px] font-mono text-zinc-500 pt-1 border-t border-zinc-100">
              OOD Filter: Cosine &lt; 0.40 rejection
            </div>
          </div>

          {/* Card 3: Diagnostic Card */}
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs hover:border-black transition-colors">
            <div className="w-10 h-10 rounded bg-zinc-100 flex items-center justify-center">
              <IconLeaf className="w-5 h-5 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">3. Phytopathological Atlas</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Provides direct agronomic guidance, causal pathogen etiology, and disease severity estimates formatted for offline field inspection.
            </p>
            <div className="text-[11px] font-mono text-zinc-500 pt-1 border-t border-zinc-100">
              Coverage: 11 PV + 27 PlantDoc classes
            </div>
          </div>

          {/* Card 4: Field Registration */}
          <div className="p-5 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs hover:border-black transition-colors">
            <div className="w-10 h-10 rounded bg-zinc-100 flex items-center justify-center">
              <IconCpu className="w-5 h-5 text-zinc-800" />
            </div>
            <h3 className="font-bold text-zinc-950 text-sm font-mono">4. In-Field 5-Shot Adaptation</h3>
            <p className="text-xs text-zinc-600 leading-relaxed">
              Enables agronomists to register novel foliar diseases on the fly with 5 reference photos. Closed-form Fisher-LDA solves discriminants in 0.53 s.
            </p>
            <div className="text-[11px] font-mono text-zinc-500 pt-1 border-t border-zinc-100">
              Adaptation: 0.53 s (zero backprop)
            </div>
          </div>

        </div>

        {/* GitHub Repository Banner */}
        <div className="p-6 rounded-md bg-white border border-zinc-200 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-xs">
          <div className="space-y-1">
            <div className="text-sm font-bold text-zinc-950 flex items-center space-x-2">
              <IconGithub className="w-4 h-4 text-zinc-700" />
              <span>BioDINO-Edge Android Source Code Repository</span>
            </div>
            <p className="text-xs text-zinc-600">
              Browse the complete Android Studio project, Kotlin modules, ONNX Runtime Mobile bindings, and Gradle configuration.
            </p>
          </div>
          <a
            href="https://github.com/reyhane-code/BioDINO-Edge-android"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center space-x-2 px-4 py-2 rounded-md bg-zinc-900 text-white font-mono text-xs uppercase tracking-wider font-semibold hover:bg-black transition-colors whitespace-nowrap"
          >
            <span>View on GitHub</span>
            <IconExternal className="w-3.5 h-3.5" />
          </a>
        </div>
      </section>

      {/* TECHNICAL ARCHITECTURE & PERFORMANCE DETAILS */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-12">
        <div className="space-y-1">
          <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 02 / EDGE ARCHITECTURE ]</span>
          <h2 className="text-2xl font-black text-zinc-950 tracking-tight">Mobile Engineering &amp; Edge Optimization Highlights</h2>
          <p className="text-xs text-zinc-500 font-mono">Key architectural decisions evaluated on physical Samsung Galaxy S24 FE (Exynos 2400e)</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-6 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs">
            <div className="text-xs font-mono text-zinc-500 uppercase font-bold tracking-wider">1. Zero GC Direct Buffer</div>
            <h3 className="text-base font-bold text-zinc-950 font-mono">Preallocated Direct Memory</h3>
            <p className="text-xs text-zinc-700 leading-relaxed">
              Allocates a single native <code>ByteBuffer.allocateDirect(1 * 3 * 224 * 224 * 4)</code> at app launch. Pixel values are extracted via direct bitwise shifts, eliminating Garbage Collector churn and dropped frames entirely.
            </p>
          </div>

          <div className="p-6 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs">
            <div className="text-xs font-mono text-[#0F5073] uppercase font-bold tracking-wider">2. Hardware Acceleration</div>
            <h3 className="text-base font-bold text-zinc-950 font-mono">INT8 ONNX Runtime Mobile</h3>
            <p className="text-xs text-zinc-700 leading-relaxed">
              Runs optimized 8-bit integer quantized ONNX sessions across 4 mobile CPU threads with NNAPI delegates, sustaining 59.78 ms Tier-1 inference latency and 149.84 ms average cascaded diagnostic speed.
            </p>
          </div>

          <div className="p-6 rounded-md bg-white border border-zinc-200 space-y-3 shadow-xs">
            <div className="text-xs font-mono text-zinc-500 uppercase font-bold tracking-wider">3. Footprint Compression</div>
            <h3 className="text-base font-bold text-zinc-950 font-mono">22.8 MB Standalone Package</h3>
            <p className="text-xs text-zinc-700 leading-relaxed">
              INT8 weight quantization shrinks the total foundation model storage footprint from ~430 MB down to 107.3 MB (a 4× reduction), fitting inside an ultra-compact 22.8 MB base release APK.
            </p>
          </div>
        </div>

        {/* DEVELOPER SETUP & BUILD GUIDE */}
        <div className="rounded-md border border-zinc-200 bg-white p-6 sm:p-8 space-y-6 shadow-xs">
          <div className="space-y-1">
            <span className="font-mono text-xs uppercase tracking-widest text-[#0F5073] font-bold">[ 03 / DEVELOPER SETUP &amp; ADB ]</span>
            <h3 className="text-lg font-black text-zinc-950 flex items-center space-x-2">
              <IconGithub className="w-5 h-5 text-zinc-700" />
              <span>Building from Source &amp; ADB Installation</span>
            </h3>
            <p className="text-xs text-zinc-500 font-mono">
              Prerequisites: JDK 17 (Adoptium / OpenJDK) and Android SDK Platform 34
            </p>
          </div>

          <div className="space-y-4">
            <div>
              <div className="flex items-center justify-between text-xs text-zinc-600 font-mono mb-1">
                <span>1. Clone Repository &amp; Compile Release APK:</span>
                <button
                  onClick={() => copyToClipboard("git clone https://github.com/reyhane-code/BioDINO-Edge-android.git; cd BioDINO-Edge-android; .\\gradlew.bat assembleRelease", "cmd1")}
                  className="text-black hover:underline flex items-center space-x-1 font-bold"
                >
                  {copiedCmd === "cmd1" ? <IconCheck className="w-3.5 h-3.5 text-emerald-600" /> : <IconCopy className="w-3.5 h-3.5" />}
                  <span>{copiedCmd === "cmd1" ? "Copied" : "Copy"}</span>
                </button>
              </div>
              <div className="p-3.5 rounded-md bg-zinc-950 font-mono text-xs text-zinc-200 border border-zinc-800 shadow-inner">
                <code>git clone https://github.com/reyhane-code/BioDINO-Edge-android.git; cd BioDINO-Edge-android; .\gradlew.bat assembleRelease</code>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs text-zinc-600 font-mono mb-1">
                <span>2. Install via ADB with USB Debugging enabled:</span>
                <button
                  onClick={() => copyToClipboard("adb install -r app/build/outputs/apk/release/app-release.apk", "cmd2")}
                  className="text-black hover:underline flex items-center space-x-1 font-bold"
                >
                  {copiedCmd === "cmd2" ? <IconCheck className="w-3.5 h-3.5 text-emerald-600" /> : <IconCopy className="w-3.5 h-3.5" />}
                  <span>{copiedCmd === "cmd2" ? "Copied" : "Copy"}</span>
                </button>
              </div>
              <div className="p-3.5 rounded-md bg-zinc-950 font-mono text-xs text-zinc-200 border border-zinc-800 shadow-inner">
                <code>adb install -r app/build/outputs/apk/release/app-release.apk</code>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between text-xs text-zinc-600 font-mono mb-1">
                <span>3. Monitor Real-Time Latency &amp; Routing Logs:</span>
                <button
                  onClick={() => copyToClipboard("adb logcat -s \"BioDINO\"", "cmd3")}
                  className="text-black hover:underline flex items-center space-x-1 font-bold"
                >
                  {copiedCmd === "cmd3" ? <IconCheck className="w-3.5 h-3.5 text-emerald-600" /> : <IconCopy className="w-3.5 h-3.5" />}
                  <span>{copiedCmd === "cmd3" ? "Copied" : "Copy"}</span>
                </button>
              </div>
              <div className="p-3.5 rounded-md bg-zinc-950 font-mono text-xs text-zinc-200 border border-zinc-800 shadow-inner">
                <code>adb logcat -s &quot;BioDINO&quot;</code>
              </div>
            </div>
          </div>
        </div>

      </section>
    </main>
  );
}
