---
okf_version: "1.0.0"
package: "biodino-edge"
title: "BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis"
license: "CC-BY-4.0"
keywords:
  - "few-shot-learning"
  - "plant-pathology"
  - "vision-foundation-models"
  - "dinov2"
  - "bioclip"
  - "fisher-discriminant-analysis"
  - "edge-ai"
  - "precision-agriculture"
resources:
  - path: "plantvillage/plantvillage dataset/color"
    type: "image-dataset"
  - path: "biodino_edge_pipeline.py"
    type: "code"
  - path: "biodino_edge_pipeline.ipynb"
    type: "interactive-notebook"
  - path: "paper/BioDINO-Edge.tex"
    type: "manuscript"
---

# BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis

[![Journal](https://img.shields.io/badge/Journal-Elsevier%20EAAI%20(Eng.%20Appl.%20Artif.%20Intell.)-blue.svg)](paper/sections/main_eaai_elsarticle.pdf)
[![Monolithic Tier-2](https://img.shields.io/badge/Monolithic%20Tier--2-97.41%25%20(Peak%2098.67%25)-brightgreen.svg)](biodino_edge_results.json)
[![Cascaded Accuracy](https://img.shields.io/badge/Full%20Cascade-97.36%25%20(149.84ms)-success.svg)](experiments/routing_calibration_validation/routing_validation_results.json)
[![Macro F1](https://img.shields.io/badge/Macro%20F1-97.09%25%20(Peak%2098.41%25)-success.svg)](biodino_edge_results.json)
[![Edge Latency](https://img.shields.io/badge/Edge%20CPU%20INT8-59.78ms%20Tier--1%20(~16.7%20FPS)-orange.svg)](experiments/edge_device_benchmark/results/benchmark_report.json)
[![Standalone Model](https://img.shields.io/badge/Standalone%20INT8-22.05%20MB-blue.svg)](biodino_edge_results.json)
[![License](https://img.shields.io/badge/License-CC--BY--4.0-lightgrey.svg)](LICENSE)

> **مجموعه پژوهشی بین‌المللی پاتولوژی گیاهی اندک‌نمونه (Few-Shot Pathology):**  
> فریم‌ورک دوگانه **BioDINO-Edge** با پیوند مدل خودنظارتی چندمقیاسی **DINOv2 Small** و مدل بنیادی زیستی **BioCLIP** به همراه **تفکیک خطی منظم فیشر (Regularized Fisher-LDA با انقباض لدویت-ولف)**، **پرامپت‌های گیاه‌شناسی پالایش‌شده** و **خودکالیبراسیون ترنسداکتیو لنگردار نرم**، روی بنچمارک ۱۱ کلاسه PlantVillage (۹,۳۳۰ تصویر آزمون، ۳۰ اپیزود) در حالت یکپارچه Tier-2 به میانگین **۹۷.۴۱٪ $\pm$ ۰.۷۱٪** (اوج یک اپیزود: **۹۸.۶۷٪**، Macro F1 میانگین **۹۷.۰۹٪**) و در سامانه کامل آبشاری دوسطحی به دقت **۹۷.۳۶٪ $\pm$ ۰.۶۹٪** با میانگین تاخیر **۱۴۹.۸۴ میلی‌ثانیه** (FNR **۰.۷۹٪ $\pm$ ۰.۳۶٪**) دست یافته است.

---

## 📊 نتایج بنچمارک و جدول‌های آزمایش‌ها (Experimental Benchmark Tables)

شماره‌گذاری و عناوین جدول‌های زیر به‌طور دقیق با نسخه فعلی مقاله (`paper/sections/main_eaai_elsarticle.pdf`) منطبق است:

### 🧪 جدول ۳ مقاله: مقایسه روش‌های اندک‌نمونه در بنچمارک PlantVillage (Table 3: Controlled Comparison on PlantVillage)

| بخش | متدولوژی / معماری | دقت ۵-کلاسه ۱-شات | دقت ۵-کلاسه ۵-شات | دقت ۱۱-کلاسه ۵-شات (Accuracy) | Macro F1 | اختلاف نسبت به بیس‌لاین ($\Delta$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **(a)** | Zero-Shot BioCLIP | ۳۸.۸۹٪ $\pm$ ۱۲.۷۸٪ | ۳۸.۸۶٪ $\pm$ ۱۲.۷۹٪ | ۱۹.۱۸٪ $\pm$ ۰.۰۲٪ | ۱۸.۴۹٪ | $-۷۴.۱۰\text{ pp}$ |
| **(a)** | Tip-Adapter (کلاسیک چندشات) | ۴۵.۱۵٪ $\pm$ ۱۳.۴۲٪ | ۶۸.۶۳٪ $\pm$ ۱۲.۸۰٪ | ۴۹.۹۷٪ $\pm$ ۱.۶۲٪ | ۴۶.۵۴٪ | $-۴۳.۳۱\text{ pp}$ |
| **(a)** | Prototypical Networks | ۸۸.۴۴٪ $\pm$ ۹.۱۳٪ | ۹۷.۴۵٪ $\pm$ ۲.۰۳٪ | ۹۳.۲۸٪ $\pm$ ۱.۲۴٪ | ۹۲.۴۷٪ | $۰.۰۰\text{ pp}$ (بیس‌لاین) |
| **(a)** | BioDINO-Edge (استقرایی Inductive) | ۸۸.۴۵٪ $\pm$ ۹.۱۲٪ | ۹۷.۹۶٪ $\pm$ ۱.۸۵٪ | ۹۵.۰۸٪ $\pm$ ۱.۲۷٪ | ۹۴.۵۱٪ | $+۱.۸۰\text{ pp}$ |
| **(a)** | **BioDINO-Edge (ترنسداکتیو یکپارچه Tier-2)** | **۹۳.۴۲٪ $\pm$ ۶.۸۳٪** | **۹۸.۷۷٪ $\pm$ ۱.۶۸٪** | **۹۷.۴۱٪ $\pm$ ۰.۷۱٪** *(اوج ۹۸.۶۷٪)* | **۹۷.۰۹٪** | **$+۴.۱۳\text{ pp}$** |
| **(a)** | **BioDINO-Edge (سامانه آبشاری کامل، جدول ۱۹)** | — | — | **۹۷.۳۶٪ $\pm$ ۰.۶۹٪** *(۱۴۹.۸۴ ms)* | **۹۷.۰۱٪** | **$+۴.۰۸\text{ pp}$** |

* **اوج تک‌اپیزود (Peak Statistical Episode):** **۹۸.۶۷٪** (با Macro F1 برابر **۹۸.۴۱٪** در جدول ۲۲؛ تک‌اجرای کانونیکال ۸-نمایی: **۹۸.۰۶٪** با Macro F1 **۹۷.۴۵٪**).
* **فاصله اطمینان ۹۵٪ آماری ترنسداکتیو (۳۰ اپیزود):** $[97.15\%, 97.67\%]$؛ نرخ منفی کاذب بیماری در آبشار (**FNR**): **۰.۷۹٪ $\pm$ ۰.۳۶٪**؛ خطای تفکیک بین‌گونه‌ای (**Cross-Species**): **۰.۰۲۱٪**.

---

### 🌿 جدول‌های ۶، ۱۱ و ۱۲ مقاله: بنچمارک میدانی PlantDoc (Field-Domain Results)

| جدول مقاله | رژیم ارزیابی / متدولوژی | تعداد کلاس ($C$) | پروتکل ۵-شات (Accuracy) | Macro F1 / نکات |
| :---: | :--- | :---: | :---: | :--- |
| **جدول ۶** | **BioDINO-Edge استقرایی (۵۰ اپیزود)** | ۵ | ۸۲.۶۰٪ $\pm$ ۱۱.۴۹٪ | میانگین ۵۰ اپیزود استاندارد |
| **جدول ۶** | **BioDINO-Edge ترنسداکتیو (۵۰ اپیزود)** | ۵ | **۸۴.۹۴٪ $\pm$ ۱۱.۱۵٪** | **$+۱۹.۲۱\text{ pp}$** نسبت به LaplacianShot (جدول ۷) |
| **جدول ۱۱** | Static Logit Blend (تک‌اجرای `seed=42`) | ۲۷ | **۵۴.۳۷٪** *(۱۳۷/۲۵۲)* | ۵۴.۸۸٪ F1 (برتر در تک‌اجرا) |
| **جدول ۱۱** | BioDINO-Edge ترنسداکتیو (تک‌اجرای `seed=42`) | ۲۷ | ۵۲.۳۸٪ *(۱۳۲/۲۵۲)* | ۵۲.۵۲٪ F1 (نسخه رسمی ۲۳۶ تایی جدول A.24: **۵۶.۷۸٪**) |
| **جدول ۱۲** | Static Logit Blend (**۳۰ سید مستقل**) | ۲۷ | ۵۷.۴۵٪ $\pm$ ۳.۱۲٪ | ۵۶.۴۳٪ F1 \| FNR ۳.۴۴٪ \| ECE **۹.۵۸٪** |
| **جدول ۱۲** | **BioDINO-Edge ترنسداکتیو ($w_{\text{sup}}=1$، ۳۰ سید)** | ۲۷ | **۵۸.۴۰٪ $\pm$ ۳.۴۷٪** | **۵۸.۵۰٪ F1** ($p=8.78\times 10^{-4}$) \| FNR **۲.۷۲٪** ($p=0.0015$) |

*(در حالت **Crop-Guided** با مشخص‌بودن گونه محصول توسط کاربر، دقت ۲۷ کلاسه روی باینری INT8/8-view به **۶۵.۴۸٪** و در ۳۰ سید FP32 به **۶۹.۸۵٪ $\pm$ ۲.۱۶٪** می‌رسد؛ در مقابل، روتر خودکار گونه دقت top-1 برابر **۷۷.۷۸٪** INT8 دارد و دقت نهایی hard-router آن **۴۶.۸۳٪** است.)*

---

### 🔬 جدول ۹ مقاله: مطالعه ابلیشن گام‌به‌گام مؤلفه‌ها در PlantVillage (Table 9: Component Ablation)

| ردیف | پیکربندی / مؤلفه معماری | دقت ۵-شات (Accuracy) | ماکرو F1 | دستاورد و تحلیل نقش مؤلفه |
| :---: | :--- | :---: | :---: | :--- |
| (1) | مسیر سریع Fast-Path تنها (DINOv2 Small) | ۸۷.۲۶٪ | ۸۵.۳۶٪ | بیس‌لاین کانتور و پچ‌های لزیون |
| (2) | مسیر عمیق Deep-Path تنها (BioCLIP ViT-B) | ۹۲.۶۰٪ | ۸۹.۸۸٪ | بیس‌لاین سلسله‌مراتب زیستی و تکسونومیک |
| (3) | پرامپت‌های متنی خالص به‌تنهایی (Text-Only) | ۱۹.۲۰٪ | ۱۸.۵۵٪ | لنگر نام‌گذاری زیستی بدون بازنمایی بصری |
| (4) | ترکیب کسینوسی ایستا (Static Cosine Blend) | ۹۴.۱۶٪ | ۹۲.۵۵٪ | ترکیب خطی پروتوتایپ‌های دیداری DINO و BioCLIP |
| (5) | ترکیب کسینوسی با افزایش داده ۸ نمایی | ۹۳.۹۰٪ | ۹۱.۵۸٪ | عدم ارتقا در غیاب مدل‌سازی کوواریانس |
| (6) | **+ تراز خطی منظم فیشر (Regularized Fisher-LDA)** | **۹۶.۰۵٪** | **۹۴.۸۳٪** | **$+۱.۸۹\text{ pp}$ بهبود ناشی از حذف واریانس بافت سبز برگ** |
| (7) | **+ بازتنظیم ترنسداکتیو تک‌اجرا (Transductive)** | **۹۸.۰۶٪** | **۹۷.۴۵٪** | **$+۲.۰۱\text{ pp}$ جبران شیفت پروتوتایپ با لنگرهای میدانی** |
| **Peak** | **اوج آماری اپیزودها (Peak Statistical Episode)** | **۹۸.۶۷٪** | **۹۸.۴۱٪** | **بالاترین دقت ثبت‌شده در ۳۰ اپیزود** |

---

### ⚡ جدول‌های ۱۴، ۱۵ و ۱۶ مقاله: پروفایل تاخیر و عملکرد سخت‌افزار لبه (Samsung Galaxy S24 FE, INT8 CPU)

| جدول | مرحله / سنجه پردازشی | میانگین $\pm$ انحراف معیار | میانه (Median) | صدک ۹۵ام ($p_{95}$) | توان عملیاتی / توضیحات |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **جدول ۱۵** | زمان لود مدل سطح ۱ / سطح ۲ | ۳۲۳.۹۲ ms / ۴۴۷.۷۱ ms | — | — | لود یک‌باره DINOv2 (۲۲MB) و BioCLIP (۸۵.۳MB) |
| **جدول ۱۵** | حداکثر مصرف رم (**Peak PSS RAM**) | **۴۹۷.۴۵ MB** | — | — | زیر سقف بودجه ۵۰۰MB لبه |
| **جدول ۱۴** | پیش‌پردازش ورودی + Tier-1 DINOv2 | ۲.۵۹ + ۵۷.۱۸ ms (**۵۹.۷۸ ms**) | ۲.۳۶ / ۵۱.۵۰ ms | ۴.۳۶ / ۶۸.۸۴ ms | **~ ۱۶.۷ FPS** در مسیر سریع |
| **جدول ۱۴** | گیت عدم قطعیت شانون ($C(x)$) | **$< ۰.۰۱$ ms** | $< 0.01$ ms | $< 0.01$ ms | تصمیم‌گیری فوری بر مبنای حاشیه و آنتروپی |
| **جدول ۱۴** | استنتاج Tier-2 BioCLIP + Fisher | ۱۰۴.۷۴ $\pm$ ۱۷.۳۹ ms | ۹۴.۲۰ ms | ۱۲۴.۹۷ ms | کل مسیر Tier-2: **۱۶۴.۵۲ ms** |
| **جدول ۱۴** | **استنتاج کامل آبشاری (تست گوشی / جریان ۳۰ اپیزود)** | **۱۴۵.۳۷ ms** / **۱۴۹.۸۴ ms** | ۱۴۷.۷۷ ms | **۱۹۶.۳۶ ms** | میانگین جریان **۶.۷ FPS** ($\le 170\text{ ms}$)؛ بار حرارتی پایدار ۱۰ دقیقه‌ای: **۴.۲۶ FPS** |
| **جدول ۱۶** | **انطباق تحلیلی بدون گرادیان (حل جبری فرم‌بسته)** | **۵۳۳.۹۹ ms ($\approx$ ۰.۵۳ ثانیه)** | — | — | به‌علاوه استخراج یک‌باره ویژگی (~۸ ثانیه برای ۱ کلاس / ۸۸.۰۶ ثانیه برای ۱۱ کلاس) |

---

## 🏗️ معماری الگوریتم (Architecture Overview)

```text
                        ┌───────────────────────────────────────┐
                        │        Input Foliage Query (x)        │
                        └───────────────────┬───────────────────┘
                                            │
                                            ▼
                        ┌───────────────────────────────────────┐
                        │        Fast-Path: DINOv2 Small        │
                        │      (22.1M params, ~20ms on CPU)     │
                        └───────────────────┬───────────────────┘
                                            │
                                            ▼
                              Margin-Entropy Uncertainty Gate
                                 C(x) = Margin * (1 - H_norm)
                                            │
                      ┌─────────────────────┴─────────────────────┐
                      │                                           │
              [C(x) >= tau_conf]                          [C(x) < tau_conf]
                      │                                           │
                      ▼                                           ▼
          ┌───────────────────────┐                   ┌───────────────────────┐
          │ Direct Fast Exit      │                   │ Deep-Path: BioCLIP    │
          │ (Real-Time >45 FPS)   │                   │ (TreeOfLife-10M CLIP) │
          └───────────────────────┘                   └───────────┬───────────┘
                                                                  │
                                                                  ▼
                                                      ┌───────────────────────┐
                                                      │ Concatenated Manifold │
                                                      │ [BioCLIP, DINO] 896-d │
                                                      └───────────┬───────────┘
                                                                  │
                                                                  ▼
                                                      ┌───────────────────────┐
                                                      │ Regularized Fisher-LDA│
                                                      │ Ledoit-Wolf Shrinkage │
                                                      └───────────┬───────────┘
                                                                  │
                                                                  ▼
                                                      ┌───────────────────────┐
                                                      │ Ensemble with Multi-  │
                                                      │ Prompt BioText Protos │
                                                      │ (Peak Acc = 98.67%)   │
                                                      └───────────────────────┘
```

---

## ⚡ راهنمای سریع راه‌اندازی (Quickstart)

### ۱. نصب وابستگی‌ها
```powershell
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### ۲. اجرای پایپلاین کامل و بنچمارک
```powershell
.\.venv\Scripts\python.exe -u pipeline\biodino_edge_pipeline.py
```

### ۳. آزمایش زنده و دموی تک‌تصویر در ترمینال (Single-Leaf Live Demo)
برای مشاهده آنی زمان استنتاج، گیت عدم قطعیت شانون و نمودار توزیع احتمالاتی یک تصویر دلخواه:
```powershell
.\.venv\Scripts\python.exe -u pipeline\demo_predict.py
```

### ۴. اجرای تعاملی در نوت‌بوک ژوپیتر
برای مصورسازی ماتریس درهم‌ریختگی، تحلیل لزیون‌ها و نمودارهای توزیع:
فایل **`pipeline/biodino_unified_pipeline.ipynb`** را در VS Code یا Jupyter باز کرده و سلول‌ها را اجرا نمایید.

### ۵. کامپایل مقاله لاتک به PDF (Compile LaTeX Paper)
برای کامپایل کدهای لاتک مقاله علمی (نسخه رسمی ژورنال *Engineering Applications of Artificial Intelligence* - Elsevier) و تولید فایل خروجی PDF همراه با مراجع BibTeX، دستورات زیر را در ترمینال (PowerShell / Command Prompt) اجرا کنید:

```powershell
cd paper/sections
pdflatex -synctex=1 -interaction=nonstopmode main_eaai_elsarticle.tex
bibtex main_eaai_elsarticle
pdflatex -synctex=1 -interaction=nonstopmode main_eaai_elsarticle.tex
pdflatex -synctex=1 -interaction=nonstopmode main_eaai_elsarticle.tex
cd ../..
```


---

## 📁 ساختار نهایی و توضیح تفصیلی فایل‌های مخزن (Repository Structure & File Guide)

```text
research-few-shot/
│
├── pipeline/                           # 🚀 پوشه ماژولار پایپلاین، اسکریپت‌ها و نوت‌بوک یکپارچه
│   ├── biodino_edge_pipeline.py        # پایپلاین اصلی پایتون (سورس کامل و مستقل الگوریتم)
│   ├── biodino_unified_pipeline.ipynb   # نوت‌بوک تعاملی یکپارچه ژوپیتر (۵ بخش کامل)
│   ├── demo_predict.py                 # ⚡ ابزار تعاملی ترمینال برای اسکن و پیش‌بینی زنده تک‌برگ با نمودار میله‌ای
│   ├── export_edge_models.py           # ⚙️ اسکریپت اکسپورت سرتاسری مدل به ONNX و کوانتیزاسیون پویای INT8
│   ├── generate_architecture_diagram.py # 📐 اسکریپت تولید دیاگرام معماری (شکل ۱ مقاله)
│   ├── generate_saliency_and_calibration.py # 🔬 اسکریپت استخراج سلف‌اتنشن DINOv2 و نمودارهای کالیبراسیون ECE
│   └── taxonomic_prompts.py            # 🌿 پایگاه دانش واژگانی پرامپت‌های تکسونومیک گیاه‌پزشکی
├── biodino_edge_results.json           # 📊 گزارش عددی نتایج بنچمارک رسمی SOTA
├── CHANGELOG.md                        # 📜 تاریخچه تفصیلی تغییرات، نوآوری‌ها و نتایج در هر نسخه
├── requirements.txt                    # 📋 فهرست وابستگی‌های نرم‌افزاری با پشتیبانی CUDA 12.4
├── datapackage.json                    # 📦 متادیتای استاندارد Open Knowledge (OKF) نسخه ۲.۱
├── pyrefly.toml                        # ⚙️ پیکربندی اتصال محیط ادیتور به پایتون مجازی .venv
├── README.md                           # 📄 معرفی رسمی پروژه، چکیده، متدولوژی و راهنمای اجرا
│
├── cache_artifacts/                    # ⚡ کَش محاسبات سنگین جهت بازتولید آنی زیر ۱ ثانیه
│   └── pv_novel_embeddings.pt          # بردار ویژگی‌های استخراج‌شده ۹,۳۳۰ نمونه آزمون (DINOv2 + BioCLIP)
│
├── android_app/                        # 📱 پروژه کامل اپلیکیشن نیتیو اندروید با کاتلین و Jetpack Compose
│   ├── app/src/main/assets/            # مدل کوانتیزه‌شده biodino_mobile_int8.onnx (۲۱.۴MB)
│   ├── app/src/main/java/com/biodino/  # کدهای Clean Architecture، بافر مستقیم بدون GC و UI
│   └── build.gradle.kts                # کانفیگ گریدل با پشتیبانی از اندروید ۷.۰ به بالا (minSdk 24)
│
└── paper/                              # 📝 پکیج کامل مقاله علمی آماده ارسال به ژورنال/کنفرانس
    ├── sections/                       # سورس‌های ماژولار و خروجی اصلی مقاله (Frontmatter تا Appendix)
    │   ├── main_eaai_elsarticle.tex    # کد منبع لاتک اصلی مقاله (قالب استاندارد elsarticle الزویر برای EAAI)
    │   └── main_eaai_elsarticle.pdf    # خروجی دوربین‌خوان کامپایل‌شده نهایی مقاله
    ├── fig_architecture.pdf            # 📐 دیاگرام جامع معماری دو سطحی BioDINO-Edge (شکل ۱)
    ├── fig_confusion.pdf               # 📊 ماتریس درهم‌ریختگی ۱۱ کلاسه تفکیک بالینی PlantVillage
    ├── fig_saliency.pdf                # 🔬 نقشه برجستگی بصری سلف‌اتنشن DINOv2 (۳۰۰ DPI برداری)
    ├── fig_calibration.pdf             # 📊 دیاگرام قابلیت اطمینان و کالیبراسیون ECE ده سطلی
    └── references.bib                  # بانک مراجع استاندارد BibTeX مقالات مرتبط
```

### 📋 شرح وظیفه و محتوای تک‌تک فایل‌ها:

| نام فایل / پوشه | نوع فایل | نقش در پروژه و توضیحات محتوایی |
| :--- | :---: | :--- |
| **[`android_app/`](android_app/)** | پروژه اندروید نیتیو | **اپلیکیشن کاتلین موبایل:** پروژه کامل Jetpack Compose با بافر مستقیم بدون GC، استنتاج ONNX NNAPI بلادرنگ روی دوربین گوشی (>۵۵ FPS) و پشتیبانی از اندروید ۷.۰ به بالا. |
| **[`pipeline/export_edge_models.py`](pipeline/export_edge_models.py)** | اسکریپت پایتون | **اکسپورت و کوانتیزاسیون دو سطحی:** تبدیل سرتاسری مدل پایه و مکمل به ONNX و کوانتیزاسیون پویای INT8 با تولید `biodino_mobile_int8.onnx` (۲۲MB) و `biodino_companion_int8.onnx` (۸۳MB). |
| **[`pipeline/biodino_edge_pipeline.py`](pipeline/biodino_edge_pipeline.py)** | کد منبع پایتون | **قلب اجرایی پروژه:** پایپلاین ماژولار و مستقل پایتون که تمام فرآیندهای لود مدل‌های DINOv2 و BioCLIP، استخراج بردارهای ساپورت چنددیدگاهی، نگاشت فیشر با انقباض لدویت-ولف، ارزیابی تک‌اجرای کانونیکال (۹۸.۰۶٪)، ارزیابی آماری ۳۰ اپیزودی (۹۷.۴۱٪ یکپارچه / ۹۷.۳۶٪ آبشاری) و پروفایلینگ کوانتیزاسیون INT8 روی پردازنده لبه را از صفر تا صد انجام می‌دهد. |
| **[`pipeline/biodino_unified_pipeline.ipynb`](pipeline/biodino_unified_pipeline.ipynb)** | نوت‌بوک ژوپیتر | **محیط تعاملی یکپارچه (۵ بخش):** نوت‌بوک سلف‌کانتین شامل توضیحات تئوری، لود کَش بردارها در کمتر از ۱ ثانیه، اجرای آزمون‌ها و رسم ماتریس درهم‌ریختگی ۱۱ کلاسه (سیب، انگور و سیب‌زمینی). |
| **[`pipeline/demo_predict.py`](pipeline/demo_predict.py)** | ابزار تعاملی پایتون | **دموی تک‌تصویر زنده در ترمینال:** ابزار سبک CLI جهت اسکن بلادرنگ تصویر هر برگ دلخواه، نمایش تاخیر به میلی‌ثانیه، تصمیم گیت شانون و رسم نمودار میله‌ای ASCII توزیع احتمال ۱۱ بیماری. |
| **[`pipeline/generate_architecture_diagram.py`](pipeline/generate_architecture_diagram.py)** | اسکریپت ویژوالایزیشن | **تولید دیاگرام معماری:** تولید خودکار شکل ۱ مقاله (`fig_architecture.pdf`) شامل فاز ۰ آفلاین و آبشار آنلاین دو سطحی. |
| **[`pipeline/generate_saliency_and_calibration.py`](pipeline/generate_saliency_and_calibration.py)** | اسکریپت ویژوالایزیشن | **استخراج سلف‌اتنشن و کالیبراسیون ECE:** اسکریپت هوک زدن به بلوک پایانی DINOv2 جهت استخراج هیت‌مپ‌های لزیون و تولید همزمان شکل‌های `fig_saliency` و `fig_calibration`. |
| **[`biodino_edge_results.json`](biodino_edge_results.json)** | داده ساختاریافته | **سند عددی رسمی بنچمارک:** شامل ارقام دقیق دقت تک‌سید، میانگین ۳۰ اپیزودی (اوج ۹۸.۶۷٪)، فواصل اطمینان ۹۵٪، ماتریس درهم‌ریختگی عددی و تاخیرهای دقیق سخت‌افزار لبه به میلی‌ثانیه. |
| **[`CHANGELOG.md`](CHANGELOG.md)** | مستندات فنی | **گاه‌شمار پیشرفت پژوهش:** تشریح گام‌به‌گام ارتقای مدل از نسخه پایه ۲۳.۴٪ تا ۸۱.۶٪، سپس ۸۸.۰٪، ۹۴.۷٪ و در نهایت رکورد ۹۷.۴۱٪ با ذکر دقیق تغییرات اعمال‌شده در هر فاز. |
| **[`paper/sections/main_eaai_elsarticle.tex`](paper/sections/main_eaai_elsarticle.tex)** | سورس لاتک | **متن مقاله علمی:** مقاله کامل مطابق فرمت رسمی ژورنال *Engineering Applications of Artificial Intelligence* (Elsevier elsarticle) با فرمولاسیون ریاضی انقباض کوواریانس فیشر، گیت عدم قطعیت شانون و جداول کامل بنچمارک. |
| **[`paper/sections/main_eaai_elsarticle.pdf`](paper/sections/main_eaai_elsarticle.pdf)** | سند خروجی | **فایل PDF دوربین‌خوان (Camera-Ready):** خروجی کامپایل‌شده نهایی مقاله با موتور pdfTeX و مراجع BibTeX آماده ارسال به ژورنال و پرزنتیشن برای اساتید. |
| **[`paper/fig_architecture.pdf`](paper/fig_architecture.pdf)** | شکل برداری (PDF) | **دیاگرام جریان معماری (شکل ۱):** نمایش تفکیک فاز کالیبراسیون آفلاین و آبشار آنلاین دوسطحی با هدایت گیت عدم قطعیت شانون. |
| **[`paper/fig_confusion.pdf`](paper/fig_confusion.pdf)** | شکل برداری (PDF) | **ماتریس درهم‌ریختگی ۱۱ کلاسه:** تفکیک پاتولوژی‌های سیب، انگور و سیب‌زمینی و اثبات خطای بین‌گونه‌ای ناچیز ۰.۰۲۱٪. |
| **[`paper/fig_saliency.pdf`](paper/fig_saliency.pdf)** | شکل برداری (PDF) | **نقشه هوش مصنوعی توضیح‌پذیر (XAI):** کیفیت برداری ۳۰۰ DPI شامل اورلی توجه سلف‌اتنشن DINOv2 روی ۴ بیماری شاخص پاتولوژی گیاهی. |
| **[`paper/fig_calibration.pdf`](paper/fig_calibration.pdf)** | شکل برداری (PDF) | **دیاگرام قابلیت اطمینان و کالیبراسیون:** مقایسه کالیبراسیون مدل پایه در برابر مدل کالیبره‌شده BioDINO-Edge و نمایش شکاف ECE. |
| **[`paper/references.bib`](paper/references.bib)** | مراجع علمی | آرشیو BibTeX مراجع معتبر شامل مقالات DINOv2 (Meta AI), BioCLIP (Imageomics CVPR 2024), CLIP (OpenAI), Tip-Adapter و مراجع گیاه‌پزشکی. |
| **[`cache_artifacts/pv_novel_embeddings.pt`](cache_artifacts/pv_novel_embeddings.pt)** | باینری کش (۲۷MB) | ذخیره آفلاین ویژگی‌های استخراج‌شده ۹,۳۳۰ نمونه آزمون جهت بازتولید آنی زیر ۱ ثانیه. |
| **[`datapackage.json`](datapackage.json)** | متادیتا OKF | شناسنامه استاندارد بسته داده باز (Open Knowledge Foundation) نسخه ۲.۱ جهت بازآفرینی شفاف علمی. |
| **[`requirements.txt`](requirements.txt)** | کانفیگ پایتون | فهرست پکیج‌های پایه‌ای (`torch`, `torchvision`, `timm`, `open_clip_torch`, `scikit-learn`, `matplotlib`) با ایندکس CUDA 12.4. |
| **[`pyrefly.toml`](pyrefly.toml)** | تنظیمات ادیتور | تنظیم اتصال موتور آنالیز کد VS Code / Antigravity به مفسر پایتون ایزوله محیط مجازی `.venv`. |

---

## 📄 ارجاع علمی (Citation)

در صورت استفاده از این کدها یا متدولوژی، لطفاً به فرمت زیر به مقاله ژورنال ارجاع فرمایید:

```bibtex
@article{biodino_edge_2026,
  title={BioDINO-Edge: Gradient-Free Cascades of Frozen Vision Foundation Models for On-Device Few-Shot Plant Disease Diagnosis},
  author={Javidi Alsaadi, Reyhane and Samadzadeh, Mohammad Reza},
  journal={Engineering Applications of Artificial Intelligence},
  year={2026},
  publisher={Elsevier}
}
```
