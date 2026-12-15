import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Offline Few-Shot Edge Vision Android App | Reyhane Javidi Alsaadi",
  description:
    "Engineering overview of an offline Kotlin Android application running static INT8 ONNX vision models on ARM64 CPU with preallocated direct ByteBuffers and closed-form enrollment.",
  robots: {
    index: false,
    follow: true,
  },
  alternates: {
    canonical: "https://reyhane-code.github.io/projects/edge-vision-android/",
  },
  authors: [{ name: "Reyhane Javidi Alsaadi", url: "mailto:reyhane.code@gmail.com" }],
};

export default function EdgeVisionAndroidLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
