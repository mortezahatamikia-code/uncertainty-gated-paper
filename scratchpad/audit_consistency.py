import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

# All distinctive numbers from the NEW aug table
NEW = {
    "97.40": "v=1 transductive mean (NEW)",
    "97.98": "v=8 transductive mean (NEW)",
    "95.85": "full pipeline first-10 inductive",
    "97.87": "full pipeline first-10 transductive",
    "96.09": "v=8 inductive mean",
    "0.573": "rho* v=1",
    "0.580": "rho* v=2",
    "0.420": "rho* v=4",
    "0.258": "rho* v=8",
    "0.229": "rho* geo8",
    "0.104": "rho* photo8",
    "0.072": "rho* replicate8",
}

print("=== Where each NEW aug-table number appears (outside tab:aug_sensitivity) ===\n")
for num, desc in NEW.items():
    hits = []
    for fn in ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
               "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
               "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex"]:
        p = sec / fn
        if not p.exists():
            continue
        lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
        in_tab = False
        for ln, line in enumerate(lines, 1):
            if "\\label{tab:aug_sensitivity}" in line:
                in_tab = True
            if in_tab and "\\end{table}" in line:
                in_tab = False
                continue
            if in_tab:
                continue
            if re.search(r"(?<![\d.])" + re.escape(num) + r"(?![\d])", line):
                hits.append((fn, ln, line.strip()[:160]))
    if hits:
        print(f"{num}  ({desc})")
        for fn, ln, txt in hits:
            print(f"    {fn}:{ln}  {txt}")
        print()
