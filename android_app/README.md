# BioDINO-Edge Android

[![Version](https://img.shields.io/badge/Release-v1.0.1%20(Build%202)-blue)](#-getting-started)
[![Platform](https://img.shields.io/badge/Platform-Android%207.0%2B%20(API%2024%2B)-3DDC84?logo=android&logoColor=white)](https://developer.android.com)
[![Kotlin](https://img.shields.io/badge/Kotlin-2.0%20%7C%20Compose%20M3-7F52FF?logo=kotlin&logoColor=white)](https://kotlinlang.org)
[![Runtime](https://img.shields.io/badge/Inference-ONNX%20Runtime%20Mobile-005CED)](https://onnxruntime.ai)
[![Quantization](https://img.shields.io/badge/Precision-INT8%20Quantized-success)](#dual-tier-on-device-inference)
[![Offline](https://img.shields.io/badge/Network-100%25%20Offline%20Inference-green)](#-overview)
[![License](https://img.shields.io/badge/License-CC--BY--4.0-lightgrey)](LICENSE)

---

## Overview

**BioDINO-Edge Android** is a 100% offline, on-device plant pathology scanner built with Kotlin, Jetpack Compose (Material 3), CameraX, and ONNX Runtime Mobile. It is designed for field diagnosis of foliar diseases without requiring cellular connectivity or cloud APIs.

---

## Inference Pipeline & Capabilities

```text
┌────────────────────────────────────────────────────────┐
│            Android CameraX / Gallery Input             │
│  640x640 RGBA_8888, KEEP_ONLY_LATEST, Tap-to-Focus,    │
│  Pinch-to-Zoom, EXIF-safe ARGB_8888 Gallery Decode     │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│      ImageQualityEvaluator & PreallocatedTensor        │
│  Laplacian Blur & Darkness Guard + 224x224 Center-Crop │
│  Direct FloatBuffer (NCHW RGB, ImageNet Normalization) │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│       BioDinoOnnxEngine (ONNX Runtime Mobile)          │
│  - Tier-1: Bundled DINOv2-Small INT8 (~22 MB)          │
│  - Tier-2: Optional Companion INT8 (~85.3 MB)          │
│  - NNAPI (Android 10+, >=3.5 GB RAM, >=6 cores)        │
│    with automatic multi-threaded CPU fallback          │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│       InferenceMath & Reactive Compose Presentation    │
│  - Shannon Margin-Entropy Confidence & Foliage OOD Gate│
│  - In-Field 1-to-5-Shot Custom Class Enrollment        │
│  - Freeze/Resume Scan, Eco Mode (~15 FPS), Torch, TTS  │
│  - Botanical Atlas, Dosage Calculator & Weather Window │
└────────────────────────────────────────────────────────┘
```

### Dual-Tier On-Device Inference
* **Tier-1 Base Model (Bundled, ~22 MB):** `biodino_mobile_int8.onnx` is packaged directly inside the APK (`assets/`). It outputs base class probabilities across 11 crop pathology/healthy classes (Apple, Grape, Potato), a confidence score, a 384-dimensional L2-normalized DINOv2 embedding, and a foliage score.
* **Tier-2 Companion Model (Optional In-App Download, ~85.3 MB):** `biodino_companion_int8.onnx` can be downloaded directly from the in-app **Model Manager** sheet. When active, it is loaded from internal storage and refines base class probabilities using both `input_leaf` and `dino_features`.

### Image Quality & Uncertainty Gating
* **Pre-Inference Quality Checks:** `ImageQualityEvaluator` evaluates center-crop luminance and discrete Laplacian variance to flag dark or blurred frames before reporting results.
* **Foliage & OOD Confidence Gate:** `InferenceMath` combines base probabilities with custom prototype logits, applies softmax, and computes Shannon margin-entropy confidence (`margin * (1 - normEntropy) * foliageGate`) alongside foliage-score and dot-product OOD guards.

### In-Field 1-to-5-Shot Custom Enrollment
* Growers and scouts can enroll new plant diseases directly on the device using **1 to 5 leaf photos** (plus optional healthy baseline photos).
* `ScanViewModel` extracts 384-dimensional DINOv2 embeddings per shot, computes the L2-normalized mean prototype, and stores it locally for live inference.

---

## Mobile App Features

* **Live Camera & Gallery Modes:** Real-time CameraX viewfinder with **Tap-to-Focus**, **Pinch-to-Zoom**, **Freeze/Resume** frame capture, **Torch** toggle, and **Eco Mode** (~15 FPS throttling). Gallery mode decodes `ARGB_8888` bitmaps safely with EXIF orientation correction.
* **Hands-Free Text-to-Speech (TTS):** `TtsManager` announces locked diagnoses (`>= 0.35` smoothed confidence) with cooldown protection and localized disease names.
* **Botanical Atlas (`presentation/atlas/`):** Reference catalog of supported crop pathologies, symptoms, and treatment guidance.
* **Dosage Calculator (`presentation/dosage/`):** Computes chemical dilution plans for 20L backpack sprayers and 1000L tractor tanks.
* **Weather Window Advisory (`presentation/weather/`):** Evaluates wind, temperature, and humidity inputs for spray drift, evaporation, and wash-off risk.
* **Scan History (`presentation/history/`):** Stores past locked diagnoses locally in `SharedPreferences` with summary statistics.
* **Multilingual & RTL Support:** Full UI localization for **English**, **Persian (فارسی)** with full RTL layout and `Vazirmatn` typography, **French**, and **German**.

---

## Architecture & Package Structure

```text
com.biodino.edge/
├── BioDinoApp.kt                               # Application entry point
├── MainActivity.kt                             # Single-Activity host with Edge-to-Edge display
│
├── data/
│   ├── engine/
│   │   ├── BioDinoOnnxEngine.kt                # ONNX Runtime sessions, NNAPI & CPU fallback
│   │   ├── InferenceMath.kt                    # Custom prototype fusion, softmax & OOD gating
│   │   └── PreallocatedTensor.kt               # Direct FloatBuffer NCHW ImageNet preprocessing
│   ├── image/
│   │   ├── BitmapUtils.kt                      # Safe ARGB_8888 decoding, EXIF fix & center-crop
│   │   └── ImageQualityEvaluator.kt            # Laplacian blur & darkness detection
│   ├── locale/
│   │   ├── AppLanguage.kt                      # English, Persian, French, German enum
│   │   ├── AppStrings.kt                       # Localization contract
│   │   └── [English|Persian|French|German]Strings.kt
│   ├── network/
│   │   └── ModelDownloadManager.kt             # Companion ONNX downloader with redirect handling
│   ├── repository/
│   │   ├── CustomPrototypesRepository.kt       # SharedPreferences persistence for 1-5-shot classes
│   │   ├── PathologyCatalog.kt                 # Base 11 classes, metadata & treatment plans
│   │   └── ScanHistoryRepository.kt            # SharedPreferences scan history log
│   └── service/
│       └── TtsManager.kt                       # On-device Text-to-Speech announcer
│
├── domain/
│   ├── model/                                  # CustomEnrolledDisease, DiagnosisResult, DiseaseInfo, DosagePlan, ScanHistoryItem
│   └── repository/                             # ICustomPrototypesRepository, IScanHistoryRepository
│
└── presentation/
    ├── atlas/                                  # Botanical Atlas sheet
    ├── care/                                   # Plant Care guide sheet
    ├── common/                                 # Shared UI components & language dialog
    ├── diagnostic/                             # DiagnosticCard, ConfidenceBar, TreatmentProtocolCard
    ├── dosage/                                 # DosageCalculatorSheet & tank/chemical selectors
    ├── enrollment/                             # FewShotEnrollmentSheet (1-to-5-shot workflow)
    ├── history/                                # HistorySheet & summary header
    ├── modelmanager/                           # ModelManagementSheet (Tier-2 companion downloader)
    ├── scan/                                   # CameraPreview, ReticleOverlay, ScanFloatingDock, Top/Bottom Bars
    ├── theme/                                  # Dark forest/emerald palette & Vazirmatn/default typography
    ├── viewmodel/                              # ScanViewModel, ScanUiState, FrameAnalysis & Download Coordinators
    └── weather/                                # WeatherWindowSheet
```

---

## Getting Started

### Current Build
* **Version:** `1.0.1` (`versionCode = 2`)
* **Min SDK:** API 24 (Android 7.0) | **Target / Compile SDK:** API 35 (Android 15)

### Option A: Install Pre-Compiled APK
Download the latest release APK (`BioDINO-Edge-v1.0.1-*.apk`) from [Releases](https://github.com/mortezahatamikia-code/uncertainty-gated-paper/releases).

### Option B: Build from Source

#### Prerequisites
* Android Studio Ladybug (2024.2+) or IntelliJ IDEA
* JDK 17 (Temurin recommended)
* Android SDK 35 (API 24 minimum)

```bash
# Clone the repository
git clone https://github.com/mortezahatamikia-code/uncertainty-gated-paper.git
cd uncertainty-gated-paper/android_app

# Build debug APK
./gradlew assembleDebug --no-daemon

# Or build release APK
./gradlew assembleRelease --no-daemon
```

### GitHub Actions Automated CI/CD
The release workflow (`.github/workflows/build-release.yml`) builds multi-ABI APKs, generates SHA-256 checksums, extracts release notes from [`CHANGELOG.md`](CHANGELOG.md), and publishes GitHub Releases on version tags (e.g., `v1.0.1`).

---

## License
This project is licensed under the [Creative Commons Attribution 4.0 International (CC-BY-4.0)](LICENSE).
