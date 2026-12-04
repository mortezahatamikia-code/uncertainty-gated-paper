import re, pathlib, json
from collections import defaultdict

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
FILES = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

def clean(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(label|ref|path|url|bibliography|bibliographystyle|includegraphics)(\[[^\]]*\])?\{[^}]*\}", "", t)
    t = re.sub(r"\\(cite|citep|citet)[pt]?\*?(?:\[[^\]]*\])*\{[^}]*\}", "", t)
    t = re.sub(r"\\(begin|end)\{[^}]*\}(\{[^}]*\})?", "", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", "", t)
    t = re.sub(r"[{}$~]", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t

# quantify: number followed (within 25 chars) by a unit keyword
UNIT = r"(?:\\?%|ms|s\b|MB|MiB|MB|GB|FPS|fps|pp|MB|M|K|k|×|x\b|MAC|views|episodes|queries|leaves|images|classes|params|samples|seeds)"
pat = re.compile(r"(\d[\d,{}]*\.?\d*)\s*(?:\\,)?\s*(" + UNIT + r")")

hits = []
for fn in FILES:
    p = sec / fn
    if not p.exists():
        continue
    lines = clean(p.read_text(encoding="utf-8", errors="replace")).split("\n")
    for ln, line in enumerate(lines, 1):
        for m in pat.finditer(line):
            a = max(0, m.start() - 90)
            b = min(len(line), m.end() + 90)
            hits.append(dict(file=fn, line=ln, val=m.group(1), unit=m.group(2),
                             ctx=re.sub(r"\s+", " ", line[a:b]).strip()))

print(f"quantified occurrences: {len(hits)}")
pathlib.Path(r"E:\work\research-few-shot\scratchpad\quant.json").write_text(
    json.dumps(hits, ensure_ascii=False, indent=0), encoding="utf-8")

# group by normalized value+unit to spot repeats
g = defaultdict(list)
for h in hits:
    v = h["val"].replace("{", "").replace("}", "").replace(",", "")
    g[(v, h["unit"])].append((h["file"], h["line"]))

print("\n=== values appearing 3+ times (candidate cross-references) ===")
for (v, u), locs in sorted(g.items(), key=lambda kv: -len(kv[1])):
    if len(locs) >= 3:
        print(f"  {v:>10s} {u:6s}  x{len(locs):2d}  {locs[:6]}")
