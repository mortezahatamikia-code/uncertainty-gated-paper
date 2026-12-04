import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

# numbers that came from tab:aug_sensitivity (old values) or its prose
OLD_AUG = ["97.37", "97.96", "97.92", "97.31", "97.01", "95.85", "0.258", "0.229", "0.104", "0.072"]

# per-file scan with context, excluding the table itself
for fn in ["05_results.tex", "10_appendix.tex", "03_problem_formulation.tex", "08_discussion.tex", "09_conclusion.tex"]:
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
        for num in OLD_AUG:
            if re.search(r"(?<![\d.])" + re.escape(num) + r"(?![\d])", line):
                s = line.strip()
                i = line.find(num)
                ctx = s[max(0, i-110):i+110]
                print(f"[{fn}:{ln}] '{num}'")
                print(f"    ...{ctx.strip()}...")
