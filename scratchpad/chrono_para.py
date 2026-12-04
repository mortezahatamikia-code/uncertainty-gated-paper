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

total_viol = 0
per_file = []
for fn in files:
    p = pathlib.Path(r"E:\work\research-few-shot\paper\sections") / fn
    if not p.exists():
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    # split into paragraphs by blank lines
    paras = re.split(r"\n\s*\n", txt)
    for pi, para in enumerate(paras):
        seq = []
        for m in CITE_RE.finditer(para):
            keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
            yrs = [years.get(k) for k in keys]
            # within-cite
            for i in range(1, len(yrs)):
                if yrs[i-1] and yrs[i] and yrs[i] < yrs[i-1]:
                    per_file.append(("WITHIN", fn, pi, m.group(0), yrs))
                    total_viol += 1
            if yrs and yrs[0]:
                seq.append((yrs[0], m.group(0)))
        for i in range(1, len(seq)):
            if seq[i][0] < seq[i-1][0]:
                per_file.append(("ACROSS", fn, pi, f"{seq[i-1][1]} -> {seq[i][1]}", (seq[i-1][0], seq[i][0])))
                total_viol += 1

print(f"TOTAL paragraph-level violations: {total_viol}\n")
for kind, fn, pi, cite, yrs in per_file:
    print(f"[{kind}] {fn} para#{pi}: {cite}")
    print(f"        years: {yrs}")
