import re, pathlib

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
files = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

model_keys = {
    "DINOv2": "oquab2023dinov2",
    "BioCLIP": "stevens2024bioclip",
    "LaplacianShot": "ziko2020laplacian",
    "TIM": "boudiaf2020transductive",
    "prototype rectification": "liu2020bdcspn",
    "BD-CSPN": "liu2020bdcspn",
    "Tip-Adapter": "zhang2022tip",
}

for fn in files:
    p = pathlib.Path(r"E:\work\research-few-shot\paper\sections") / fn
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    txt_clean = re.sub(r"(?<!\\)%.*", "", txt)
    lines = txt_clean.split("\n")
    for ln, line in enumerate(lines, 1):
        # skip table rows (contain multiple &) and captions? keep captions
        is_tabrow = line.count("&") >= 2
        for name, key in model_keys.items():
            for m in re.finditer(re.escape(name), line):
                before = line[max(0, m.start()-2):m.start()]
                # is there a \cite within 60 chars after the name occurrence?
                after = line[m.end():m.end()+80]
                has_cite = bool(CITE_RE.search(after))
                if not has_cite:
                    tag = "TABROW" if is_tabrow else "PROSE"
                    ctx = line.strip()
                    if len(ctx) > 220:
                        s = max(0, m.start()-70)
                        ctx = "..." + line[s:m.end()+110].strip() + "..."
                    print(f"[{tag}] {fn}:{ln}  {name}  (no cite)")
                    print(f"        {ctx}")
