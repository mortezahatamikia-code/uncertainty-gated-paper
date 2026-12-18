# بستهٔ نهایی Submission — BioDINO-Edge (EAAI)

**ژورنال هدف:** *Engineering Applications of Artificial Intelligence* (EAAI), Elsevier  
**نوع مقاله:** Original Research Article  
**تاریخ آماده‌سازی بسته:** 2026-12-14  
**فرآیند داوری:** Double-anonymized (دوسویه ناشناس)

> فایل اصلی مقاله به‌صورت تک‌ستونه (`preprint,12pt`) و کاملاً بی‌نام (بدون نام نویسندگان، دانشگاه، ORCID، CRediT و لینک شخصی گیت‌هاب) مطابق راهنمای رسمی EAAI آماده و به عنوان مقاله نام‌گذاری شده است.

---

## ۱) خلاصهٔ انطباق با قوانین EAAI (تاریخ: 2026-12-14)

| مورد | قانون رسمی EAAI | وضعیت بسته |
|---|---|---|
| قالب manuscript | single-column (شرط desk-reject) | ✅ `preprint,12pt` |
| تعداد صفحات | حداکثر ۵۰ صفحه | ✅ **۴۰ صفحه** |
| حجم فایل PDF | کمتر از ۱۰۰ MB | ✅ **2.82 MB** |
| چکیده | حداکثر ۲۵۰ کلمه | ✅ **۲۱۴ کلمه** |
| تفکیک سهم AI و کاربرد مهندسی در چکیده | شرط desk-reject | ✅ هر دو صریح در چکیده تفکیک شده‌اند |
| اختصارهای تعریف‌نشده در عنوان و چکیده | ممنوع (شرط desk-reject) | ✅ `FNR`، `Fisher-LDA`، `CPU`، `DINOv2-Small` و `BioCLIP` در چکیده تعریف و `FPS`/`MB`/`ARM64` به‌صورت کامل نوشته شده‌اند |
| Keywords | ۱ تا ۶ کلیدواژه بدون `and`/`of` | ✅ **۶ کلیدواژه** |
| Highlights | ۳ تا ۵ بولت، هر کدام ≤ ۸۵ کاراکتر | ✅ **۵ بولت** (۷۹ تا ۸۲ کاراکتر) |
| فایل جداگانه `Title Page` | الزامی (Double anonymized) | ✅ `title_page.pdf` و `title_page.tex` |
| مقالهٔ کاملاً بی‌نام | الزامی + متادیتای Author خالی | ✅ بررسی‌شده؛ صفر مورد افشای هویت |
| Declaration of Generative AI | الزامی، قبل از References | ✅ داخل manuscript و `title_page` |
| Funding & Competing Interest | الزامی | ✅ `title_page` + `declaration_of_competing_interest.docx` |

---

## ۲) فهرست فایل‌های پوشه `submission_eaai/`

| فایل | نقش | محل آپلود در Editorial Manager |
|---|---|---|
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.pdf` | نسخهٔ نهایی بی‌نام مقاله برای داوران | **Manuscript** |
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.tex` (+ `.bbl`, `references.bib`, `elsarticle.cls`, `elsarticle-num.bst`) | سورس کامل یک‌فایله و بی‌نام LaTeX | **LaTeX source** (در صورت نیاز یا در مرحله Production) |
| `title_page.pdf` (+ `title_page.tex`) | صفحه عنوان شامل نام، دانشگاه، ORCID، CRediT، Funding و بیانیه‌ها | **Title Page** |
| `cover_letter.pdf` / `cover_letter.docx` (`cover_letter.md`) | کاور لتر رسمی شامل تفکیک AI vs. Engineering | **Cover Letter** |
| `highlights.docx` (`highlights.txt`) | ۵ بولت Highlights (۷۹–۸۲ کاراکتر) | **Highlights** |
| `figures/fig_architecture.png`, `fig_confusion.png`, `fig_risk_coverage.png`, `fig_tau_sensitivity.png` | شکل‌های 600 DPI PNG بدون متن مخفی وکتور (2026-12-17) | **Figure** (آپلود جداگانه هر شکل) |
| `graphical_abstract.pdf` | شکل معماری به‌عنوان Graphical Abstract | **Graphical Abstract** (اختیاری) |
| `declaration_of_competing_interest.docx` (`.md`) | بیانیه تعارض منافع (یا خروجی ابزار `declarations.elsevier.com`) | **Declaration of Interest** |
| `data_availability_statement.docx` (`.md`) | بیانیه داده و کد (Option C) | **Data Availability** |
| `README.md` | راهنمای داخلی | *آپلود نشود* |

---

## ۳) کارهای کوچک باقی‌مانده قبل از کلیک Submit

1. تکمیل آدرس پستی دقیق (خیابان و کد پستی) دانشگاه در `title_page.tex` در صورت الزام فرم و بازکامپایل `title_page.pdf`.
2. دریافت خروجی رسمی ابزار <https://declarations.elsevier.com/> به جای فایل نمونه `declaration_of_competing_interest.docx` (اختیاری ولی توصیه‌شده).
3. وارد کردن کدهای **Inspec classification** (تا ۶ کد) در فرم سابمیت (`https://submit.elsevier.com/EAAI`).
4. هنگام آپلود در Editorial Manager، PDF ترکیب‌شده توسط سیستم را باز کنید و مطمئن شوید بخش `Manuscript` هیچ نام/لینک شخصی ندارد (و در صورت تمایل به حفظ داوری دوسویه ناشناس، گزینه انتشار عمومی هم‌زمان روی **SSRN** را انتخاب نکنید).
