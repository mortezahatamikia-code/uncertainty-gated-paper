# Changelog

All notable changes to the BioDINO-Edge Android application are documented in this file.

## v1.0.2 - 2026-12-20
### Highlights
* **Tier-1 Mahalanobis Fast Path:** Updated bundled `biodino_mobile_int8.onnx` (~22.1 MB) to the calibrated 8-view Ledoit-Wolf Mahalanobis head with Bayesian healthy-class cost weighting ($\beta_h = 0.70$).
* **Closed-Form On-Device Enrollment:** Added `MahalanobisSolver` (EJML dense Cholesky) with `base_dino_support_stats.bin` for gradient-free 1-to-5-shot custom class enrollment.
* **Companion Download Migration:** Updated `ModelDownloadManager` to download `biodino_companion_int8.onnx` (~85.3 MB) from `https://github.com/reyhane-code/BioDINO-Edge`.
* **Release Packaging Fix:** Updated release build workflow and PowerShell script to pick up versioned APK output filenames (`BioDINO-Edge-v*-release.apk`).

## v1.0.1 - 2026-11-11
### Documentation & Synchronization
* **Repository Synchronization:** Synchronized master branch and tag v1.0.1 with full assets and release documentation.

## v1.0.0 - 2026-11-06
### Highlights
* **Initial Stable Release:** Official launch of the BioDINO-Edge mobile application.
* **On-Device Edge Inference:** Real-time plant disease diagnosis powered by ONNX Runtime.
* **Dual-Tier Model Architecture:** Built-in lightweight baseline model (~22 MB) with optional in-app download for the Tier-2 companion model (~85 MB).
* **Multi-Language Support:** Full localization for English, French, German and Persian.
