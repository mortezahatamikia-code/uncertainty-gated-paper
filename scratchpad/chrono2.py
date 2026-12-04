import re, pathlib

bib = pathlib.Path(r"E:\work\research-few-shot\paper\sections\references.bib").read_text(encoding="utf-8")
years = {}
for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", bib, re.S):
    k, body = m.group(1).strip(), m.group(2)
    y = re.search(r"year\s*=\s*\{?(\d{4})", body)
    years[k] = int(y.group(1)) if y else None

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
files = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

within = []
across = []
last_cmd = None
for fn in files:
    p = pathlib.Path(r"E:\work\research-few-shot\paper\sections") / fn
    if not p.exists(): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    prev = None
    for m in CITE_RE.finditer(txt):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        yrs = [years.get(k) for k in keys]
        # within-cite
        for i in range(1, len(yrs)):
            if yrs[i-1] and yrs[i] and yrs[i] < yrs[i-1]:
                within.append((fn, m.group(0), keys, yrs))
        # across-cite boundary
        if prev and yrs and yrs[0] and prev[3]:
            if yrs[0] < prev[3]:
                across.append((prev, (fn, m.group(0), keys, yrs)))
        prev = (fn, m.group(0), keys, yrs[0])
    last_cmd = prev

print("### WITHIN-CITE descents (fixable by reordering keys, zero text change):")
seen = set()
for fn, cmd, keys, yrs in within:
    sig = (fn, cmd)
    if sig in seen: continue
    seen.add(sig)
    print(f"  [{fn}] {cmd}")
    print(f"       years in written order: {yrs}")
print(f"  count = {len(seen)}\n")

print("### ACROSS-CITE descents (need prose/order work):")
for prev, cur in across:
    print(f"  {prev[0]}: {prev[1]}  ->  {cur[0]}: {cur[1]}")
    print(f"       {years.get(prev[2][-1])} -> {years.get(cur[2][0])}")
print(f"  count = {len(across)}")
