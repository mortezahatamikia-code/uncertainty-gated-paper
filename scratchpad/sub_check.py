import re, pathlib

p = pathlib.Path(r"E:\work\research-few-shot\submission_eaai\main_anonymized.tex")
txt = p.read_text(encoding="utf-8", errors="replace")
clean = re.sub(r"(?<!\\)%.*", "", txt)
lines = clean.split("\n")

checks = [
    ("A1 (method: DINOv2 ViT-S/14 cite)", r"DINOv2 ViT-S/14 \(patch size 14, 384-D\)"),
    ("A2 (results: LaplacianShot cite)", r"re-implementation of LaplacianShot"),
    ("B1 (RW first sentence)", r"Foliar pathology often involves novel diseases"),
    ("B3 (RW DINOv2/BioCLIP)", r"Self-supervised transformers such as DINOv2"),
    ("B4 (RW PEFT/Tip-Adapter/Fisher)", r"Tip-Adapter avoids gradient steps"),
    ("B5 (RW transductive baselines)", r"strong baselines when the backbone is frozen"),
    ("B6 (RW selective triage)", r"not calibrated for selective triage"),
    ("C1 (intro large labeled datasets)", r"heavy reliance on large labeled datasets"),
    ("C2 (intro under-researched)", r"remain under-researched"),
    ("C3 (problem: cloud servers)", r"rather than depend on cloud servers"),
    ("C5 (setup Snell protocol)", r"episodic \$N\$-way \$K\$-shot protocol"),
    ("E1 (problem: DINOv2-Small dims)", r"using DINOv2-Small \(\$d_1 = 384\$\)"),
    ("E2 (method: couples two frozen)", r"couples two frozen backbones"),
    ("hughes2015 usage", r"hughes2015plantvillage"),
]
for label, pat in checks:
    found = []
    for i, line in enumerate(lines, 1):
        if re.search(pat, line):
            found.append(i)
    if found:
        print(f"[FOUND] {label}: lines {found}")
        for ln in found[:1]:
            s = clean.split("\n")[ln-1]
            # print cite context
            cites = re.findall(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{[^}]*\}", s)
            print(f"         cites on that line: {cites}")
    else:
        print(f"[absent] {label}")
