import React from "react";
import Link from "next/link";
import type { Metadata } from "next";
import { IconApp, IconChevronRight, IconArrowLeft, IconGithub } from "@/components/Icons";

export const metadata: Metadata = {
  title: "Open-Source Software & Edge Systems | Reyhane Javidi Alsaadi",
  description:
    "Production-grade open-source software, edge AI applications, and high-performance mobile systems engineered by Reyhane Javidi Alsaadi.",
  alternates: {
    canonical: "https://reyhane-code.github.io/projects/",
  },
  openGraph: {
    title: "Open-Source Software & Edge Systems | Reyhane Javidi Alsaadi",
    description:
      "Production-grade open-source software, edge AI applications, and high-performance mobile systems engineered by Reyhane Javidi Alsaadi.",
    url: "https://reyhane-code.github.io/projects/",
    type: "website",
    images: [
      {
        url: "https://reyhane-code.github.io/figures/fig_architecture.png",
        width: 1200,
        height: 630,
        alt: "Open-Source Software & Systems - Reyhane Javidi Alsaadi",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Open-Source Software & Edge Systems | Reyhane Javidi Alsaadi",
    description:
      "Production-grade open-source software, edge AI applications, and high-performance mobile systems engineered by Reyhane Javidi Alsaadi.",
    images: ["https://reyhane-code.github.io/figures/fig_architecture.png"],
  },
};

export default function ProjectsCatalogPage() {
  return (
    <main className="min-h-screen bg-[#fafaf9] text-zinc-900 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-12">
      <div className="space-y-4 border-b border-zinc-200 pb-6">
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-xs font-mono text-zinc-500 hover:text-zinc-950 transition-colors"
        >
          <IconArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Author CV &amp; Dossier</span>
        </Link>
        <div className="space-y-1">
          <div className="inline-flex items-center space-x-2 text-xs font-mono text-zinc-700">
            <span className="w-2 h-2 bg-[#E30613] rounded-xs" />
            <span>02 // OPEN-SOURCE SOFTWARE &amp; SYSTEMS</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold text-zinc-950 tracking-tight">
            Open-Source Software &amp; Systems
          </h1>
        </div>
        <p className="text-sm text-zinc-600 max-w-2xl leading-relaxed">
          Production-grade engineering software, mobile AI applications, and embedded tools engineered by Reyhane Javidi Alsaadi.
        </p>
      </div>

      <div className="space-y-6">
        {/* Featured Project 1: BioDINO-Edge Android */}
        <div className="p-6 sm:p-8 border border-zinc-200 bg-white space-y-5 shadow-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono font-medium">
              PyTorch &amp; ONNX Runtime Mobile
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              Samsung Galaxy S24 FE (Exynos 2400e)
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-950 text-white text-xs font-mono font-medium">
              22.8 MB Standalone Package
            </span>
          </div>

          <div className="space-y-2 border-b border-zinc-200 pb-4">
            <h2 className="text-2xl font-bold text-zinc-950 leading-snug tracking-tight">
              BioDINO-Edge Mobile: On-Device Deployment &amp; Hardware Benchmarking
            </h2>
            <p className="text-sm text-zinc-600 font-mono">
              Physical Android testbed executing quantized vision foundation cascades with zero cloud dependence
            </p>
          </div>

          <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed">
            Evaluates on-device few-shot inference using dynamic INT8 quantization on mobile CPU threads. Implements parameter-free Ledoit-Wolf covariance shrinkage in 0.53 s, and a joint Shannon entropy and top-2 margin gate delivering 59.78 ms fast-path inference on routine foliage.
          </p>

          <div className="pt-2 flex flex-wrap gap-2.5">
            <Link
              href="/projects/biodino-edge-android/"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-zinc-950 text-white font-medium text-xs hover:bg-zinc-800 transition-colors"
            >
              <IconApp className="w-3.5 h-3.5" />
              <span>Explore Android App Showcase</span>
              <IconChevronRight className="w-3.5 h-3.5" />
            </Link>
            <a
              href="https://github.com/reyhane-code"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-white text-zinc-900 border border-zinc-300 hover:border-zinc-950 hover:bg-zinc-50 font-medium text-xs transition-colors"
            >
              <IconGithub className="w-3.5 h-3.5 text-zinc-600" />
              <span>GitHub Profile</span>
            </a>
          </div>
        </div>

        {/* Featured Project 2: Full-Stack Web Development */}
        <div className="p-6 sm:p-8 border border-zinc-200 bg-white space-y-5 shadow-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-0.5 rounded bg-zinc-950 text-white text-xs font-mono font-medium">
              Next.js 16 &amp; React 19
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              TypeScript &amp; Tailwind CSS
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              GitHub Actions CI/CD
            </span>
          </div>

          <div className="space-y-2 border-b border-zinc-200 pb-4">
            <h2 className="text-2xl font-bold text-zinc-950 leading-snug tracking-tight">
              Full-Stack Academic Portfolio &amp; Interactive Research Platform
            </h2>
            <p className="text-sm text-zinc-600 font-mono">
              Production-grade, offline-ready web application showcasing research monographs and verified academic transcripts
            </p>
          </div>

          <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed">
            Engineered with Next.js 16 App Router, TypeScript, and Tailwind CSS. Features static export architecture with automated GitHub Actions CI/CD pipelines, interactive data visualizers, responsive zero-layout-shift UI, and dual-mode document inspection for official academic certificates.
          </p>

          <div className="pt-2 flex flex-wrap gap-2.5">
            <Link
              href="/"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-zinc-950 text-white font-medium text-xs hover:bg-zinc-800 transition-colors"
            >
              <span>Explore Live Platform</span>
              <IconChevronRight className="w-3.5 h-3.5" />
            </Link>
            <a
              href="https://github.com/reyhane-code"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-white text-zinc-900 border border-zinc-300 hover:border-zinc-950 hover:bg-zinc-50 font-medium text-xs transition-colors"
            >
              <IconGithub className="w-3.5 h-3.5 text-zinc-600" />
              <span>Source Code</span>
            </a>
          </div>
        </div>

        {/* Featured Project 3: Scalable Web Services & Microservices */}
        <div className="p-6 sm:p-8 border border-zinc-200 bg-white space-y-5 shadow-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-0.5 rounded bg-zinc-950 text-white text-xs font-mono font-medium">
              Node.js &amp; NestJS
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              PostgreSQL &amp; Redis
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              RESTful Microservices
            </span>
          </div>

          <div className="space-y-2 border-b border-zinc-200 pb-4">
            <h2 className="text-2xl font-bold text-zinc-950 leading-snug tracking-tight">
              Scalable Enterprise Web Services &amp; Microservices Architecture
            </h2>
            <p className="text-sm text-zinc-600 font-mono">
              High-throughput backend service layer with strict dependency injection and caching
            </p>
          </div>

          <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed">
            Designed modular backend microservices applying layered architecture, dependency injection, and RESTful API standards. Modeled relational database schemas in PostgreSQL with index optimization; integrated in-memory Redis stores for caching, session stores, and rate-limiting.
          </p>

          <div className="pt-2 flex flex-wrap gap-2.5">
            <a
              href="https://github.com/reyhane-code"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-zinc-950 text-white font-medium text-xs hover:bg-zinc-800 transition-colors"
            >
              <IconGithub className="w-3.5 h-3.5" />
              <span>Explore GitHub Repositories</span>
            </a>
          </div>
        </div>
      </div>
    </main>
  );
}

