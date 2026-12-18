import React from "react";
import Link from "next/link";
import type { Metadata } from "next";
import { IconPaper, IconDownload, IconChevronRight, IconArrowLeft } from "@/components/Icons";

export const metadata: Metadata = {
  title: "Research Overview | Reyhane Javidi Alsaadi",
  description:
    "Graduate research overview in Vision Foundation Models, Few-Shot Learning, and Edge AI by Reyhane Javidi Alsaadi.",
  alternates: {
    canonical: "https://reyhane-code.github.io/research/",
  },
  openGraph: {
    title: "Research Overview | Reyhane Javidi Alsaadi",
    description:
      "Graduate research overview in Vision Foundation Models, Few-Shot Learning, and Edge AI by Reyhane Javidi Alsaadi.",
    url: "https://reyhane-code.github.io/research/",
    type: "website",
    images: [
      {
        url: "https://reyhane-code.github.io/reyhane-javidi.webp",
        width: 800,
        height: 1000,
        alt: "Research Overview - Reyhane Javidi Alsaadi",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Research Overview | Reyhane Javidi Alsaadi",
    description:
      "Graduate research overview in Vision Foundation Models, Few-Shot Learning, and Edge AI by Reyhane Javidi Alsaadi.",
    images: ["https://reyhane-code.github.io/reyhane-javidi.webp"],
  },
};

export default function ResearchCatalogPage() {
  return (
    <main className="min-h-screen bg-[#fafaf9] text-zinc-900 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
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
            <span>01 // RESEARCH IN PROGRESS</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold text-zinc-950 tracking-tight">
            Research Manuscripts
          </h1>
        </div>
        <p className="text-sm text-zinc-600 max-w-2xl leading-relaxed">
          Graduate research outputs by Reyhane Javidi Alsaadi in Computer Vision, Vision Foundation Models, and Edge AI.
        </p>
      </div>

      <div className="space-y-6">
        {/* Featured Manuscript (Double-Blind Safe) */}
        <div className="p-6 sm:p-8 border border-zinc-200 bg-white space-y-5 shadow-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-0.5 rounded bg-zinc-950 text-white text-xs font-mono font-medium">
              Lead / First Author
            </span>
            <span className="px-2.5 py-0.5 rounded bg-amber-50 text-amber-900 border border-amber-200 text-xs font-mono">
              Under Double-Blind Review • Elsevier EAAI
            </span>
            <span className="px-2.5 py-0.5 rounded bg-zinc-100 text-zinc-800 border border-zinc-200 text-xs font-mono">
              Few-Shot Learning &bull; Edge AI
            </span>
          </div>

          <div className="space-y-2 border-b border-zinc-200 pb-4">
            <h2 className="text-2xl font-bold text-zinc-950 leading-snug tracking-tight">
              Backpropagation-Free Few-Shot Visual Classification via Multi-Tier Edge Adaptation
            </h2>
            <p className="text-sm text-zinc-800 font-medium">
              <strong className="text-zinc-950 underline decoration-zinc-400">Reyhane Javidi Alsaadi</strong> (First &amp; Corresponding Author) and Mohammad Reza Samadzadeh
            </p>
            <p className="text-xs text-zinc-500 font-mono">
              Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran
            </p>
          </div>

          <p className="text-xs sm:text-sm text-zinc-600 leading-relaxed">
            Develops a backpropagation-free multi-tier architecture combining frozen visual and vision–language foundation encoders with closed-form covariance regularization and uncertainty-aware routing on an offline mobile CPU. To preserve double-anonymized peer review, the exact manuscript title, domain specifics, repository URL, figures, and benchmark tables are withheld from public pages and shared privately upon academic inquiry.
          </p>

          <div className="pt-2 flex flex-wrap gap-2.5">
            <Link
              href="/research/edge-vision/"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-zinc-950 text-white font-medium text-xs hover:bg-zinc-800 transition-colors"
            >
              <IconPaper className="w-3.5 h-3.5" />
              <span>View High-Level Summary</span>
              <IconChevronRight className="w-3.5 h-3.5" />
            </Link>
            <a
              href="mailto:reyhane.code@gmail.com?subject=Confidential%20Manuscript%20Request&body=Dear%20Reyhane,%0A%0AI%20would%20like%20to%20request%20a%20confidential%20copy%20of%20your%20submitted%20manuscript.%0A%0ABest%20regards,"
              className="inline-flex items-center space-x-2 px-4 py-2 rounded bg-white text-zinc-900 border border-zinc-300 hover:border-zinc-950 hover:bg-zinc-50 font-medium text-xs transition-colors"
            >
              <IconDownload className="w-3.5 h-3.5 text-zinc-600" />
              <span>Request Confidential Manuscript</span>
            </a>
          </div>
        </div>
      </div>
    </main>
  );
}

