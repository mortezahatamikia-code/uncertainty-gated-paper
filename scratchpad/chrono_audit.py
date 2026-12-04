import re, pathlib

bib = pathlib.Path(r"E:\work\research-few-shot\paper\sections\references.bib").read_text(encoding="utf-8")
years = {}
for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", bib, re.S):
    k, body = m.group(1).strip(), m.group(2)
    y = re.search(r"year\s*=\s*\{?(\d{4})", body)
    years[k] = int(y.group(1)) if y else None

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

files = [
    "00_frontmatter.tex", "01_introduction.tex", "02_related_work.tex",
    "03_problem_formulation.tex", "03_methodology.tex", "04_experimental_setup.tex",
    "05_results.tex", "08_discussion.tex", "09_conclusion.tex",
    "10_appendix.tex", "11_backmatter.tex",
]

seq = []
for fn in files:
    p = pathlib.Path(r"E:\work\research-few-shot\paper\sections") / fn
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    for m in CITE_RE.finditer(txt):
        pos = m.start()
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                seq.append((fn, pos, k, years.get(k)))

print("=== Checking chronological monotonicity of citation order ===\n")
viol = []
for i in range(1, len(seq)):
    prev, cur = seq[i-1], seq[i]
    if prev[3] is None or cur[3] is None:
        continue
    if cur[3] < prev[3]:
        viol.append((prev, cur))

print(f"Total citations in reading order: {len(seq)}")
print(f"Year-decreasing (backward) citation steps: {len(viol)}\n")
for prev, cur in viol:
    print(f"  {prev[3]} {prev[2]:26s} ({prev[0]}) -> {cur[3]} {cur[2]:26s} ({cur[0]})  [DESCENT {cur[3]-prev[3]:+d}]")
