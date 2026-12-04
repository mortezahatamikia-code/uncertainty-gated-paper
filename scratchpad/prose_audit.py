import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
FILES = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

def sentences(text):
    text = re.sub(r"(?<!\\)%.*", "", text)
    # protect abbreviations
    for a in ("e.g.","i.e.","et al.","vs.","cf.","approx.","Sec.","Fig.","Eq.","No.","Ref.","Tab."):
        text = text.replace(a, a.replace(".", "\x00"))
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.replace("\x00",".").strip() for p in parts if p.strip()]

print("="*30, "EM-DASH occurrences (Layer 1: remove entirely)", "="*30)
for fn in FILES:
    p = sec/fn
    if not p.exists(): continue
    for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if re.search(r"---|\u2014|\u2013", line):
            n = len(re.findall(r"---|\u2014|\u2013", line))
            s = line.strip()
            print(f"  {fn}:{ln} ({n}x)  {s[:200]}")

print("\n"+"="*30, "-ING TAILS that fake depth (Layer 1)", "="*30)
tail = re.compile(r",\s+(highlighting|underscoring|demonstrating|showcasing|emphasizing|illustrating|confirming|reflecting|enabling|allowing|ensuring|providing|suggesting|indicating|revealing|yielding|contributing to|leading to)\b", re.I)
for fn in FILES:
    p = sec/fn
    if not p.exists(): continue
    for ln, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        for m in tail.finditer(line):
            s = line.strip()
            i = max(0, m.start()-120)
            print(f"  {fn}:{ln}  '{m.group(0).strip()}'")
            print(f"       ...{line[i:m.end()+80].strip()}...")

print("\n"+"="*30, "LONG SENTENCES (>45 words) (Layer 2.11)", "="*30)
for fn in FILES:
    p = sec/fn
    if not p.exists(): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    for s in sentences(txt):
        w = len(s.split())
        if w > 45:
            # locate line
            base = re.sub(r"(?<!\\)%.*", "", txt)
            ln = base.find(s[:40])
            ln = base[:ln].count("\n")+1 if ln>=0 else 0
            print(f"  {fn}:~{ln}  ({w} words)")
            print(f"       {s[:320]}...")
