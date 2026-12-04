import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

checks = [
    # (label, file, search regex, what to print)
    ("Tier-1 fallback accuracy at tau=0.35",
     "05_results.tex", r"99\.(73|69|7)"),
    ("Tier-1 accuracy sweep values",
     "05_results.tex", r"99\.(93|73|78)"),
    ("Fast-exit coverage",
     "05_results.tex", r"(11\.95|14\.02|10\.02)"),
    ("Cascaded accuracy",
     "05_results.tex", r"97\.(93|36|41)"),
    ("Transition noise 0.02pp",
     "05_results.tex", r"0\.02\\?,?\\?pp"),
    ("PlantDoc 27-way transductive",
     "10_appendix.tex", r"(58\.40|59\.19|52\.38|56\.35)"),
    ("FNR values",
     "05_results.tex", r"(0\.60|0\.79|0\.70|0\.42|0\.16|0\.66)"),
]

for label, fn, pat in checks:
    p = sec / fn
    text = p.read_text(encoding="utf-8", errors="replace")
    print(f"\n### {label}  [{fn}]")
    for ln, line in enumerate(text.split("\n"), 1):
        if re.search(pat, line):
            s = re.sub(r"\s+", " ", line).strip()
            print(f"  {ln:4d}: {s[:230]}")
