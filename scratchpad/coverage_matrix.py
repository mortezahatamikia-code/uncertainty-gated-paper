import re, pathlib
CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
base = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

# check each model: is it cited in every independent unit where it is introduced?
units = {
    "00_frontmatter.tex": "abstract/highlights",
    "01_introduction.tex": "intro",
    "02_related_work.tex": "RW",
    "03_problem_formulation.tex": "problem",
    "03_methodology.tex": "method",
    "04_experimental_setup.tex": "setup",
    "05_results.tex": "results",
    "08_discussion.tex": "discussion",
    "09_conclusion.tex": "conclusion",
    "10_appendix.tex": "appendix",
}
targets = {
    "oquab2023dinov2": "DINOv2",
    "stevens2024bioclip": "BioCLIP",
    "ziko2020laplacian": "LaplacianShot",
    "boudiaf2020transductive": "TIM",
    "liu2020bdcspn": "BD-CSPN",
    "zhang2022tip": "Tip-Adapter",
}
print(f"{'model':14s} " + " ".join(f"{u[:9]:>9s}" for u in units.values()))
for key, label in targets.items():
    row = []
    for fn in units:
        p = base / fn
        txt = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        txt = re.sub(r"(?<!\\)%.*", "", txt)
        cited = any(key in [x.strip() for x in m.group(1).split(",")] for m in CITE_RE.finditer(txt))
        row.append("  CITED " if cited else "    -   ")
    print(f"{label:14s} " + " ".join(f"{c:>9s}" for c in row))
