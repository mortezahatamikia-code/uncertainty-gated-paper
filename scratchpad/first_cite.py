import re, pathlib
CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

# find first cited occurrence line of each model key, per file
targets = {
    "oquab2023dinov2": "DINOv2",
    "stevens2024bioclip": "BioCLIP",
    "ziko2020laplacian": "LaplacianShot",
    "boudiaf2020transductive": "TIM",
    "liu2020bdcspn": "BD-CSPN/prototype rectification",
    "zhang2022tip": "Tip-Adapter",
}
files = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

print("=== First CITED occurrence of each model key ===")
for key, label in targets.items():
    found = None
    for fn in files:
        p = pathlib.Path(r"E:\work\research-few-shot\paper\sections") / fn
        if not p.exists(): continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        txt = re.sub(r"(?<!\\)%.*", "", txt)
        for m in CITE_RE.finditer(txt):
            if key in [x.strip() for x in m.group(1).split(",")]:
                found = (fn, txt[:m.start()].count("\n")+1)
                break
        if found: break
    print(f"  {label:32s} first cited: {found}")

print("\n=== Abstract / Highlights region (00_frontmatter) citation presence ===")
fm = pathlib.Path(r"E:\work\research-few-shot\paper\sections\00_frontmatter.tex").read_text(encoding="utf-8")
print("  any \\cite in frontmatter:", bool(CITE_RE.search(fm)))
