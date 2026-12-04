import re, pathlib, json

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
FILES = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

def clean(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(label|ref|path|url|bibliography|bibliographystyle)\{[^}]*\}", "", t)
    t = re.sub(r"\\(cite|citep|citet)[pt]?\*?(?:\[[^\]]*\])*\{[^}]*\}", "", t)
    t = re.sub(r"\\(includegraphics)(\[[^\]]*\])?\{[^}]*\}", "", t)
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\{[^}]*\})?", "", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", t)
    t = re.sub(r"[{}$~]", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t

rows = []
for fn in FILES:
    p = sec / fn
    if not p.exists():
        continue
    lines = clean(p.read_text(encoding="utf-8", errors="replace")).split("\n")
    for ln, line in enumerate(lines, 1):
        for m in re.finditer(r"(?<![\w.])\d[\d,{}\.]*\d|\d", line):
            tok = m.group(0)
            a = max(0, m.start() - 70)
            b = min(len(line), m.end() + 70)
            rows.append({"file": fn, "line": ln, "num": tok, "ctx": line[a:b].strip()})

print(f"total numeric occurrences: {len(rows)}")
pathlib.Path(r"E:\work\research-few-shot\scratchpad\nums.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
print("written scratchpad/nums.json")
