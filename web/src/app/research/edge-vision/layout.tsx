import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "On-Device Few-Shot Edge Vision Research | Reyhane Javidi Alsaadi",
  description:
    "High-level overview of ongoing research in gradient-free few-shot visual classification on edge hardware. Manuscript details shared privately during double-blind review.",
  robots: {
    index: false,
    follow: true,
  },
  alternates: {
    canonical: "https://reyhane-code.github.io/research/edge-vision/",
  },
  authors: [
    { name: "Reyhane Javidi Alsaadi", url: "mailto:reyhane.code@gmail.com" },
    { name: "Mohammad Reza Samadzadeh" },
  ],
};

export default function EdgeVisionResearchLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}

