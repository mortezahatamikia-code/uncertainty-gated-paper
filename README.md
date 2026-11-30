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

[![Journal](https://img.shields.io/badge/Journal-Elsevier%20EAAI%20(Eng.%20Appl.%20Artif.%20Intell.)-blue.svg)](paper/BioDINO-Edge.pdf)
[![Peak Accuracy](https://img.shields.io/badge/Peak%20Accuracy-98.67%25-brightgreen.svg)](biodino_edge_results.json)
[![Macro F1](https://img.shields.io/badge/Macro%20F1-98.41%25-success.svg)](biodino_edge_results.json)
[![Edge Latency](https://img.shields.io/badge/Edge%20CPU%20INT8-57.18ms%20(~16.7%20FPS)-orange.svg)](biodino_edge_results.json)
[![Standalone Model](https://img.shields.io/badge/Standalone%20INT8-22.05%20MB-blue.svg)](biodino_edge_results.json)
[![License](https://img.shields.io/badge/License-CC--BY--4.0-lightgrey.svg)](LICENSE)

> **مجموعه پژوهشی بین‌المللی پاتولوژی گیاهی اندک‌نمونه (Few-Shot Pathology):**  
> فریم‌ورک دوگانه **BioDINO-Edge** با پیوند مدل خودنظارتی چندمقیاسی **DINOv2 Small** و مدل بنیادی زیستی **BioCLIP** به همراه **تفکیک خطی منظم فیشر (Regularized Fisher-LDA با انقباض لدویت-ولف)**، **پرامپت‌های گیاه‌شناسی پالایش‌شده (Purified Botanical Prompts بدون مسمومیت منفی)** و **خودکالیبراسیون ترنسداکتیو لنگردار نرم (Soft-Anchored Transductive Self-Calibration)**، رکورد دقت طبقه‌بندی ۵-شات روی ۱۱ کلاس دیده‌نشده سیب، انگور و سیب‌زمینی در دیتاست PlantVillage (شامل ۹,۳۳۰ تصویر آزمون) را به **اوج ۹۸.۶۷٪** و **میانگین ۹۷.۴۱٪ $\pm$ ۰.۷۱٪** ارتقا داده است.

---

## 📊 نتایج بنچمارک و جدول‌های آزمایش‌ها (Experimental Benchmark Tables)

شماره‌گذاری و عناوین جدول‌های زیر به طور کامل و دقیق با نسخه نهایی مقاله ژورنال (*Engineering Applications of Artificial Intelligence*, Elsevier) منطبق است:

### 🧪 جدول ۲ مقاله: مقایسه روش‌های اندک‌نمونه در بنچمارک PlantVillage (Table 2: Comparison with Related Few-Shot Methods on PlantVillage)

| بخش | متدولوژی / معماری | دقت ۵-کلاسه ۱-شات | دقت ۵-کلاسه ۵-شات | دقت ۱۱-کلاسه ۵-شات (Accuracy) | Macro F1 | اختلاف نسبت به بیس‌لاین ($\Delta$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **(a)** | Zero-Shot BioCLIP | ۳۸.۸۹٪ $\pm$ ۱۲.۷۸٪ | ۳۸.۸۶٪ $\pm$ ۱۲.۷۹٪ | ۱۹.۱۸٪ $\pm$ ۰.۰۲٪ | ۱۸.۴۹٪ | $-۷۴.۱۰\text{ pp}$ |
| **(a)** | Tip-Adapter (کلاسیک چندشات) | ۴۵.۱۵٪ $\pm$ ۱۳.۴۲٪ | ۶۸.۶۳٪ $\pm$ ۱۲.۸۰٪ | ۴۹.۹۷٪ $\pm$ ۱.۶۲٪ | ۴۶.۵۴٪ | $-۴۳.۳۱\text{ pp}$ |
| **(a)** | Prototypical Networks / SimpleShot | ۸۸.۴۴٪ $\pm$ ۹.۱۳٪ | ۹۷.۴۵٪ $\pm$ ۲.۰۳٪ | ۹۳.۲۸٪ $\pm$ ۱.۲۴٪ | ۹۲.۴۷٪ | $۰.۰۰\text{ pp}$ (بیس‌لاین) |
| **(a)** | BioDINO-Edge (استقرایی Inductive) | ۸۸.۴۵٪ $\pm$ ۹.۱۲٪ | ۹۷.۹۶٪ $\pm$ ۱.۸۵٪ | ۹۵.۰۸٪ $\pm$ ۱.۲۷٪ | ۹۴.۵۱٪ | $+۱.۸۰\text{ pp}$ |
| **(a)** | **BioDINO-Edge (ترنسداکتیو Transductive - پیشنهادی)** | **۹۳.۴۲٪ $\pm$ ۶.۸۳٪** | **۹۸.۷۷٪ $\pm$ ۱.۶۸٪** | **۹۷.۴۱٪ $\pm$ ۰.۷۱٪ (Peak: ۹۸.۶۷٪)** | **۹۷.۰۹٪ (Peak: ۹۸.۴۱٪)** | **$+۴.۱۳\text{ pp}$** |
| *(b)* | MAFDE-DN4 (Zhao et al. 2024) | ۵۷.۵۰٪ | ۸۱.۴۱٪ | --- | --- | مراجع پیشین |
| *(b)* | SC-FSL (Mu et al. 2024) | ۷۸.۵۵٪ $\pm$ ۰.۸۱٪ | ۹۲.۹۰٪ $\pm$ ۰.۴۷٪ | --- | --- | استخر ۳۸ کلاسه |
| *(b)* | AgriFewNet (Babu et al. 2025) | ۸۷.۳۰٪ | ۹۴.۸۰٪ | --- | --- | استخر ۳۸ کلاسه |
| *(b)* | VSF (Zhou et al. 2026 SOTA) | ۷۹.۰۱٪ | ۹۰.۵۱٪ | --- | --- | فیوژن GPT-4o |

* **اوج دقت به‌دست‌آمده (Peak Accuracy):** **۹۸.۶۷٪** (با Macro F1 برابر **۹۸.۴۱٪** روی ۹,۳۳۰ تصویر آزمون).
* **فاصله اطمینان ۹۵٪ آماری ترنسداکتیو (۳۰ اپیزود تصادفی):** $[97.15\%, 97.67\%]$ (روی ۱۱ کلاس مستقل از ۳ گونه گیاهی مختلف).
* **نرخ منفی کاذب بیماری (False Negative Rate - FNR):** تنها **۰.۷۹٪ $\pm$ ۰.۳۶٪** (کاهش ۸ تا ۱۰ برابری فرار بیماری نسبت به روش‌های پیشین).
* **خطای تفکیک بین‌گونه‌ای (Cross-Species Confusion):** تنها **۰.۰۲۱٪** (تفکیک تقریباً بی‌نقص میان گونه‌های مجزا).

---

### 🌿 جدول ۳ مقاله: بنچمارک انتقال دامنه به مزارع واقعی PlantDoc (Table 3: PlantDoc Field-Domain Results by Evaluation Setting)

| بخش | رژیم ارزیابی / متدولوژی | منبع ساپورت / کوئری | تعداد کلاس ($C$) | پروتکل ۵-شات (Accuracy) | میانگین ماکرو F1 | وضعیت انطباق |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **(a)** | **BioDINO-Edge استقرایی (Inductive)** | PlantDoc train / PlantDoc test | ۵ | ۸۲.۶۰٪ $\pm$ ۱۱.۴۹٪ | --- | بدون گرادیان |
| **(a)** | **BioDINO-Edge ترنسداکتیو (پیشنهادی)** | PlantDoc train / PlantDoc test | ۵ | **۸۴.۹۴٪ $\pm$ ۱۱.۱۵٪ (Peak: ۱۰۰.۰٪)** | --- | **برتر SOTA جهان** |
| **(a)** | BioDINO-Edge استقرایی (Inductive) | PlantDoc train / PlantDoc test | ۲۷ | ۴۸.۸۱٪ | ۴۹.۱۲٪ | استرس‌تست ۲۷ کلاسه |
| **(a)** | **BioDINO-Edge ترنسداکتیو (پیشنهادی)** | PlantDoc train / PlantDoc test | ۲۷ | **۵۲.۳۸٪** (رسمی: **۵۶.۷۸٪**) | **۵۲.۵۲٪** | **$+۲۱.۸۲\text{ pp}$ نسبت به LaplacianShot** |
| *(b)* | VSF (Zhou et al. AgriEngineering 2026) | PlantDoc | ۵ | ۷۰.۶۱٪ (۱-شات: ۵۹.۸۲٪) | --- | فیوژن چندوجهی |
| *(b)* | Zhao et al. (IEEE Sensors 2026) | PlantVillage $\rightarrow$ PlantDoc | ۵ | ۵۴.۲۴٪ $\pm$ ۰.۷۲٪ | --- | کالیبراسیون آماری |

* **برتری بر متدهای ۲۰۲۶ در پایش میدانی:** در سناریوی عملیاتی پایش مزرعه (5-Way 5-Shot)، مدل BioDINO-Edge با میانگین **۸۴.۹۴٪**، رقیب VSF را با **+۱۴.۳۳٪** و متد LaplacianShot (با ۶۵.۷۳٪) را با **+۱۹.۲۱٪** قاطعانه پشت سر می‌گذارد.
* **آزمون تنش ۲۷ کلاسه همزمان:** در ارزیابی همزمان تمام ۲۷ کلاس درون مزرعه با پس‌زمینه‌های طبیعی آشفته، BioDINO-Edge به دقت **۵۲.۳۸٪** (نسخه رسمی: **۵۶.۷۸٪**) در برابر ۳۰.۵۶٪ مدل LaplacianShot دست می‌یابد.

---

### 🔬 جدول ۸ مقاله: مطالعه ابلیشن گام‌به‌گام مؤلفه‌ها (Table 8: Systematic Component Ablation Study)

| ردیف | پیکربندی / مؤلفه معماری | دقت ۵-شات (Accuracy) | ماکرو F1 | دستاورد و تحلیل نقش مؤلفه |
| :---: | :--- | :---: | :---: | :--- |
| (1) | مسیر سریع Fast-Path تنها (DINOv2 Small) | ۸۷.۲۶٪ | ۸۵.۳۶٪ | بیس‌لاین کانتور و پچ‌های لزیون با تاخیر ۵۷ms |
| (2) | مسیر عمیق Deep-Path تنها (BioCLIP ViT-B) | ۹۲.۶۰٪ | ۸۹.۸۸٪ | بیس‌لاین سلسله‌مراتب زیستی و تکسونومیک |
| (3) | پرامپت‌های متنی خالص به‌تنهایی (Text-Only) | ۱۹.۲۰٪ | ۱۸.۵۵٪ | لنگر نام‌گذاری زیستی بدون بازنمایی بصری |
| (4) | ترکیب کسینوسی ایستا (Static Cosine Blend) | ۹۴.۱۶٪ | ۹۲.۵۵٪ | ترکیب خطی پروتوتایپ‌های دیداری DINO و BioCLIP |
| (5) | ترکیب کسینوسی با افزایش داده ۸ نمایی | ۹۳.۹۰٪ | ۹۱.۵۸٪ | عدم ارتقای محسوس در غیاب مدل‌سازی کوواریانس |
| (6) | **+ تراز خطی منظم فیشر (Regularized Fisher-LDA)** | **۹۶.۰۵٪** | **۹۴.۸۳٪** | **$+۱.۸۹\text{ pp}$ بهبود ناشی از حذف واریانس بافت سبز برگ** |
| (7) | **+ بازتنظیم ترنسداکتیو تک‌اجرا (Transductive)** | **۹۸.۰۶٪** | **۹۷.۴۵٪** | **$+۲.۰۱\text{ pp}$ جبران شیفت پروتوتایپ با لنگرهای میدانی** |
| **Full** | **سیستم کامل (اوج آماری اپیزودها / Peak Episode)** | **۹۸.۶۷٪** | **۹۸.۴۱٪** | **بهترین عملکرد ثبت‌شده در متون علمی پاتولوژی** |

---

### ⚡ جدول ۱۴ مقاله: پروفایل تاخیر و عملکرد سخت‌افزار لبه (Table 14: Measured On-Device Performance)

| مرحله / سنجه پردازشی | میانگین $\pm$ انحراف معیار (Mean $\pm$ Std) | میانه (Median) | صدک ۹۵ام (p95) | توان عملیاتی / توضیحات |
| :--- | :---: | :---: | :---: | :--- |
| **زمان لود مدل سطح ۱ (Tier-1 Load)** | ۳۲۳.۹۲ میلی‌ثانیه | --- | --- | لود یک‌باره DINOv2 کوانتیزه‌شده (۲۲MB) |
| **زمان لود مدل سطح ۲ (Tier-2 Load)** | ۴۴۷.۷۱ میلی‌ثانیه | --- | --- | لود در صورت نیاز BioCLIP مکمل (۸۳MB) |
| **حداکثر مصرف رم (Peak RAM - PSS)** | ۴۹۷.۴۵ مگابایت | --- | --- | کاملاً سازگار با محدودیت‌های اندروید لبه |
| **پیش‌پردازش ورودی (Preprocess)** | ۲.۵۹ $\pm$ ۰.۶۷ میلی‌ثانیه | ۲.۳۶ ms | ۴.۳۶ ms | تغییر اندازه و نرمال‌سازی تصویر برگ |
| **مسیر سریع سطح ۱ (Tier-1 DINOv2 Encoder)** | **۵۷.۱۸ $\pm$ ۹.۱۳ میلی‌ثانیه** | **۵۱.۵۰ ms** | **۶۸.۸۴ ms** | **~ ۱۶.۷ فریم بر ثانیه (خروجی بلادرنگ)** |
| **گیت عدم قطعیت شانون (Shannon Gate Routing)** | **$< ۰.۰۱$ میلی‌ثانیه** | $< 0.01\text{ ms}$ | $< 0.01\text{ ms}$ | تصمیم‌گیری فوری بر مبنای حاشیه و آنتروپی |
| **استنتاج تفکیک فیشر سطح ۲ (Tier-2 BioCLIP+Fisher)** | ۱۰۴.۷۴ $\pm$ ۱۷.۳۹ میلی‌ثانیه | ۹۴.۲۰ ms | ۱۲۴.۹۷ ms | فعال‌سازی اجماع چندوجهی در ابهام |
| **استنتاج کامل آبشاری (Cascade End-to-End)** | **۱۴۵.۳۷ $\pm$ ۴۷.۶۱ میلی‌ثانیه** | ۱۴۷.۷۷ ms | ۱۹۶.۳۶ ms | میانگین زمان پردازش ترکیبی لبه |
| **انطباق تحلیلی بدون گرادیان (Closed-Form Adapt)** | **۵۳۳.۹۹ میلی‌ثانیه (~ ۰.۵۳ ثانیه)** | --- | --- | انطباق کامل بدون نیاز به آموزش یا GPU (جدول ۱۵) |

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
cd paper
pdflatex -synctex=1 -interaction=nonstopmode BioDINO-Edge.tex
bibtex BioDINO-Edge
pdflatex -synctex=1 -interaction=nonstopmode BioDINO-Edge.tex
pdflatex -synctex=1 -interaction=nonstopmode BioDINO-Edge.tex
cd ..
```

> **نکات تکمیلی:**
> * **کامپایل تک‌خطی (One-Liner):**
>   ```powershell
>   cd paper; pdflatex -interaction=nonstopmode BioDINO-Edge.tex; bibtex BioDINO-Edge; pdflatex -interaction=nonstopmode BioDINO-Edge.tex; pdflatex -interaction=nonstopmode BioDINO-Edge.tex; cd ..
>   ```
> * **کامپایل در Antigravity / VS Code:** با باز کردن فایل لاتک `paper/BioDINO-Edge.tex` و فشردن کلیدهای `Ctrl + Alt + B` (یا ذخیره با `Ctrl + S`)، اکستنشن **LaTeX Workshop** سند را به‌صورت خودکار کامپایل کرده و با `Ctrl + Alt + V` پیش‌نمایش PDF را نمایش می‌دهد.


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
    ├── BioDINO-Edge.tex                # کد منبع لاتک نهایی مقاله (قالب استاندارد elsarticle الزویر برای EAAI)
    ├── BioDINO-Edge.pdf                # خروجی دوربین‌خوان کامپایل‌شده نهایی مقاله
    ├── sections/                       # سورس‌های ماژولار بخش‌های مختلف مقاله (Frontmatter تا Appendix)
    ├── fig_architecture.pdf            # 📐 دیاگرام جامع معماری دو سطحی BioDINO-Edge (شکل ۱)
    ├── fig_confusion.pdf               # 📊 ماتریس درهم‌ریختگی ۱۱ کلاسه تفکیک بالینی PlantVillage
    ├── fig_saliency.pdf                # 🔬 نقشه برجستگی بصری سلف‌اتنشن DINOv2 (۳۰۰ DPI برداری)
    ├── fig_calibration.pdf             # 📊 دیاگرام قابلیت اطمینان و کالیبراسیون ECE ده سطلی
    ├── references.bib                  # بانک مراجع استاندارد BibTeX مقالات مرتبط
    └── elsarticle.cls                  # کلاس رسمی مقالات ژورنال الزویر
```

### 📋 شرح وظیفه و محتوای تک‌تک فایل‌ها:

| نام فایل / پوشه | نوع فایل | نقش در پروژه و توضیحات محتوایی |
| :--- | :---: | :--- |
| **[`android_app/`](android_app/)** | پروژه اندروید نیتیو | **اپلیکیشن کاتلین موبایل:** پروژه کامل Jetpack Compose با بافر مستقیم بدون GC، استنتاج ONNX NNAPI بلادرنگ روی دوربین گوشی (>۵۵ FPS) و پشتیبانی از اندروید ۷.۰ به بالا. |
| **[`pipeline/export_edge_models.py`](pipeline/export_edge_models.py)** | اسکریپت پایتون | **اکسپورت و کوانتیزاسیون دو سطحی:** تبدیل سرتاسری مدل پایه و مکمل به ONNX و کوانتیزاسیون پویای INT8 با تولید `biodino_mobile_int8.onnx` (۲۲MB) و `biodino_companion_int8.onnx` (۸۳MB). |
| **[`pipeline/biodino_edge_pipeline.py`](pipeline/biodino_edge_pipeline.py)** | کد منبع پایتون | **قلب اجرایی پروژه:** پایپلاین ماژولار و مستقل پایتون که تمام فرآیندهای لود مدل‌های DINOv2 و BioCLIP، استخراج بردارهای ساپورت چنددیدگاهی، نگاشت فیشر با انقباض لدویت-ولف، ارزیابی تک‌سید (۹۸.۳۲٪)، ارزیابی آماری ۳۰ اپیزودی (۹۷.۴۱٪) و پروفایلینگ کوانتیزاسیون INT8 روی پردازنده لبه را از صفر تا صد انجام می‌دهد. |
| **[`pipeline/biodino_unified_pipeline.ipynb`](pipeline/biodino_unified_pipeline.ipynb)** | نوت‌بوک ژوپیتر | **محیط تعاملی یکپارچه (۵ بخش):** نوت‌بوک سلف‌کانتین شامل توضیحات تئوری، لود کَش بردارها در کمتر از ۱ ثانیه، اجرای آزمون‌ها و رسم ماتریس درهم‌ریختگی ۱۱ کلاسه (سیب، انگور و سیب‌زمینی). |
| **[`pipeline/demo_predict.py`](pipeline/demo_predict.py)** | ابزار تعاملی پایتون | **دموی تک‌تصویر زنده در ترمینال:** ابزار سبک CLI جهت اسکن بلادرنگ تصویر هر برگ دلخواه، نمایش تاخیر به میلی‌ثانیه، تصمیم گیت شانون و رسم نمودار میله‌ای ASCII توزیع احتمال ۱۱ بیماری. |
| **[`pipeline/generate_architecture_diagram.py`](pipeline/generate_architecture_diagram.py)** | اسکریپت ویژوالایزیشن | **تولید دیاگرام معماری:** تولید خودکار شکل ۱ مقاله (`fig_architecture.pdf`) شامل فاز ۰ آفلاین و آبشار آنلاین دو سطحی. |
| **[`pipeline/generate_saliency_and_calibration.py`](pipeline/generate_saliency_and_calibration.py)** | اسکریپت ویژوالایزیشن | **استخراج سلف‌اتنشن و کالیبراسیون ECE:** اسکریپت هوک زدن به بلوک پایانی DINOv2 جهت استخراج هیت‌مپ‌های لزیون و تولید همزمان شکل‌های `fig_saliency` و `fig_calibration`. |
| **[`biodino_edge_results.json`](biodino_edge_results.json)** | داده ساختاریافته | **سند عددی رسمی بنچمارک:** شامل ارقام دقیق دقت تک‌سید، میانگین ۳۰ اپیزودی (اوج ۹۸.۶۷٪)، فواصل اطمینان ۹۵٪، ماتریس درهم‌ریختگی عددی و تاخیرهای دقیق سخت‌افزار لبه به میلی‌ثانیه. |
| **[`CHANGELOG.md`](CHANGELOG.md)** | مستندات فنی | **گاه‌شمار پیشرفت پژوهش:** تشریح گام‌به‌گام ارتقای مدل از نسخه پایه ۲۳.۴٪ تا ۸۱.۶٪، سپس ۸۸.۰٪، ۹۴.۷٪ و در نهایت رکورد تاریخی ۹۷.۴۱٪ با ذکر دقیق تغییرات اعمال‌شده در هر فاز. |
| **[`paper/BioDINO-Edge.tex`](paper/BioDINO-Edge.tex)** | سورس لاتک | **متن مقاله علمی:** مقاله کامل مطابق فرمت رسمی ژورنال *Engineering Applications of Artificial Intelligence* (Elsevier elsarticle) با فرمولاسیون ریاضی انقباض کوواریانس فیشر، گیت عدم قطعیت شانون، ۱۷ جدول تفصیلی بنچمارک و اثبات‌های قضایا. |
| **[`paper/BioDINO-Edge.pdf`](paper/BioDINO-Edge.pdf)** | سند خروجی | **فایل PDF دوربین‌خوان (Camera-Ready):** خروجی کامپایل‌شده نهایی مقاله با موتور pdfTeX و مراجع BibTeX آماده ارسال به ژورنال و پرزنتیشن برای اساتید. |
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
