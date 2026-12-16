# Elsevier EAAI Double-Anonymized Submission Guide

**Target Journal:** *Engineering Applications of Artificial Intelligence* (Elsevier)  
**Review Model:** Double-anonymized peer review (single-column `elsarticle` `preprint,12pt` format)  
**Upload-Ready Folder:** [`eaai_double_blind_package/`](file:///d:/Research/uncertainty-gated-paper/submission_eaai/eaai_double_blind_package)

> All files inside `eaai_double_blind_package/` are stored in a **flat root-level structure** (no nested `figures/` or `sections/` subfolders), as required by Elsevier's Editorial Manager LaTeX compiler.

---

## 1. File-by-File Upload Mapping (Editorial Manager)

| File in `eaai_double_blind_package/` | Editorial Manager Item Type | Visible to Reviewers? | Notes |
|---|---|---|---|
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.pdf` | **Manuscript** (or generated from LaTeX source) | Yes (Anonymized) | Single-column, 40 pages, 0.92 MB, empty `/Author` metadata, zero identity leaks |
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.tex` + `.bbl` + `references.bib` + `elsarticle.cls` + `elsarticle-num.bst` | **LaTeX Source Files** | Yes (compiled PDF) | Flattened paths (no `\graphicspath{{figures/}}`), pre-compiled `.bbl` included |
| `fig_architecture.pdf`, `fig_confusion.pdf`, `fig_risk_coverage.pdf`, `fig_tau_sensitivity.pdf` | **Figure** (and LaTeX figure assets) | Yes (Anonymized) | Latest vector PDFs at flat root level |
| `title_page.pdf` (source: `title_page.tex`) | **Title Page** | **No** (Editor only) | Contains Title, Authors, Affiliations, Corresponding Author, ORCID, Acknowledgments, CRediT, Funding, Competing Interests, GitHub URL, Generative AI disclosure |
| `cover_letter.pdf` / `cover_letter.docx` | **Cover Letter** | **No** (Editor only) | Synced to latest phone-test metrics (`0.14 s` split-head, `43.10 ms` / `125.22 ms` / `84.92 ms`, `11.78 FPS`, `454.53 MB` peak PSS), dated Dec 16, 2026 |
| `highlights.docx` (`highlights.txt`) | **Highlights** | Yes | 5 bullets, 79–82 characters each (limit: 3–5 bullets, max 85 chars including spaces) |
| `graphical_abstract.pdf` | **Graphical Abstract** | Yes | Updated vector architecture schematic (15.06 × 6.81 in, >1328 × 531 px equivalent at 300 DPI) |
| `declaration_of_competing_interest.docx` | **Declaration of Interest** | Editor / Form | Standard Elsevier "no competing interests" declaration signed by both authors |
| `data_availability_statement.docx` | **Data Availability** | Yes (Anonymized) | Withholds personal GitHub URL for double-blind review; lists public PlantVillage & PlantDoc links + Option C archival note |

---

## 2. Pre-Submission Portal Checklist

1. **Title Page Postal Address (if requested by form):** `title_page.tex` lists `Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran`. Add street/postcode if the Editorial Manager form requires a full postal street address.
2. **Inspec Classification Codes:** Select up to 6 relevant Inspec classification codes in the Editorial Manager metadata step.
3. **Declarations Tool (Optional):** If the portal prompts for the official Elsevier Declarations PDF (`https://declarations.elsevier.com/`), upload that generated PDF or `declaration_of_competing_interest.docx`.
4. **SSRN Preprint Opt-Out:** If you wish to preserve strict double-anonymized review, **decline** optional simultaneous posting to SSRN during submission.
5. **Final PDF Check:** Inspect the system-built submission PDF in Editorial Manager before final approval to confirm the **Manuscript** section shows no author names, affiliations, or personal URLs.
