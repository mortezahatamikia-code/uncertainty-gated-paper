# Elsevier EAAI Double-Anonymized Submission Guide

**Target Journal:** *Engineering Applications of Artificial Intelligence* (Elsevier)  
**Review Model:** Double-anonymized peer review (single-column `elsarticle` `preprint,12pt` format)  
**Upload-Ready Folder:** `submission_eaai/eaai_double_blind_package/`  
**Updated:** December 22, 2026

> All 17 files inside `eaai_double_blind_package/` are upload-ready files in a **flat root-level structure** (no nested subfolders and no LaTeX build artifacts or duplicate formats), as required by Elsevier's Editorial Manager. Editable source copies (`title_page.tex`, `cover_letter.md`, `cover_letter.docx`, `highlights.txt`) are kept one level up in `submission_eaai/`.

---

## 1. File-by-File Upload Mapping (Editorial Manager)

| File in `eaai_double_blind_package/` | Editorial Manager Item Type | Visible to Reviewers? | Notes |
|---|---|---|---|
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.pdf` | **Manuscript** | Yes (Anonymized) | Single-column, 41 pages, empty `/Author` metadata, zero identity leaks, pure 7-bit ASCII source, Gemini AI disclosure |
| `BioDINO-Edge_Gradient-Free_Cascades_of_Frozen_Vision_Foundation_Models_for_On-Device_Few-Shot_Plant_Disease_Diagnosis.tex` + `references.bib` + `elsarticle.cls` + `elsarticle-num.bst` | **LaTeX Source Files** | Yes (compiled PDF) | Flattened paths; embeds all 6 PNG figures directly; bibliography synced to `paper/sections/references.bib` |
| `fig_architecture.png`, `fig_whitening_geometry.png`, `fig_android_deployment.png`, `fig_confusion.png`, `fig_tau_sensitivity.png`, `fig_risk_coverage.png` | **Figure** (LaTeX figure assets) | Yes (Anonymized) | High-DPI PNGs at flat root level synced to `paper/sections/` |
| `title_page.pdf` | **Title Page** | **No** (Editor only) | Contains Title, Authors, Affiliations, Corresponding Author, ORCID, Acknowledgments, CRediT, Funding, Competing Interests, GitHub URL, Google Gemini AI disclosure |
| `cover_letter.pdf` | **Cover Letter** | **No** (Editor only) | Dated December 22, 2026; concise prose summary of AI & engineering contributions, Title Page repository note, and Google Gemini AI disclosure |
| `highlights.docx` | **Highlights** | Yes | 5 bullets, 76–81 characters each (limit: 3–5 bullets, max 85 chars including spaces) |
| `graphical_abstract.pdf` | **Graphical Abstract** | Yes | Generated from latest `fig_architecture.png` (`w_sup Weight`, `FIFO / Top-k`, `~23.6 MB` APK) |
| `declaration_of_competing_interest.docx` | **Declaration of Interest** | Editor / Form | Replace with official export from `https://declarations.elsevier.com/` if required by Editorial Manager |
| `data_availability_statement.docx` | **Data Availability** | Yes (Anonymized) | Withholds personal GitHub URL for double-blind review; lists public PlantVillage & official PlantDoc (2,334/236) links + Option C archival note |

---

## 2. Pre-Submission Portal Checklist

1. **Title Page Postal Address (if requested by form):** `submission_eaai/title_page.tex` lists `Department of Computer Engineering, Dr. Shariaty Technical University, Tehran, Iran`. Add full street address/postcode before final upload if the Editorial Manager form requires it.
2. **Official Competing Interests File:** Optionally generate the official `.docx`/`.pdf` from `https://declarations.elsevier.com/` to replace the custom `declaration_of_competing_interest.docx`.
3. **Inspec Classification Codes:** Select up to 6 relevant Inspec classification codes in the Editorial Manager metadata step.
4. **SSRN Preprint Opt-Out:** If you wish to preserve strict double-anonymized review, **decline** optional simultaneous posting to SSRN during submission.
5. **Final PDF Check:** Inspect the system-built submission PDF in Editorial Manager before final approval to confirm the **Manuscript** section shows no author names, affiliations, or personal URLs, and that all 6 PNG figures render crisply.
