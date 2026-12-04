import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

def strip_latex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\begin\{equation\}.*?\\end\{equation\}", " [EQ] ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " [M] ", t)
    t = re.sub(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{[^}]*\}", "", t)
    t = re.sub(r"\\(label|ref|path|url|textbf|textit|subsection|subsubsection|section)\{[^}]*\}", "", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", "", t)
    t = re.sub(r"[{}]", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    return t

def sents(t):
    for a in ("e.g.", "i.e.", "et al.", "vs.", "cf.", "approx.", "Sec.", "Fig.", "Eq.", "No.", "Ref.", "Tab.", "etc."):
        t = t.replace(a, a.replace(".", "\x00"))
    out = []
    for p in re.split(r"(?<=[.!?])\s+", t):
        p = p.replace("\x00", ".").strip()
        if p:
            out.append(p)
    return out

TARGETS = ["01_introduction.tex", "02_related_work.tex", "03_problem_formulation.tex",
           "03_methodology.tex", "04_experimental_setup.tex", "05_results.tex"]

print("="*25, "SENTENCES > 40 WORDS in touched region", "="*25)
for fn in TARGETS:
    p = sec/fn
    txt = strip_latex(p.read_text(encoding="utf-8", errors="replace"))
    for s in sents(txt):
        w = len(s.split())
        if w > 40 and "[EQ]" not in s and len(s) > 60:
            print(f"\n  [{fn}] {w} words")
            print(f"  {s}")

print("\n\n"+"="*25, "SUSPECT AI PHRASES (curated, no false positives)", "="*25)
CURATED = [
    (r"\bsynthesi[sz]es\b", "synthesizes (AI-ish verb)"),
    (r"\bparadigm", "paradigm (hype word)"),
    (r"\bdynamically matching\b", "-ing tail"),
    (r"\bwhich keeps\b", "which-clause tacked on"),
    (r"\benabling\b", "-ing tail / enabling"),
    (r"\bensuring\b", "-ing tail / ensuring"),
    (r"\bdemonstrating\b", "over-claim verb"),
    (r"\bconfirms?\b", "over-claim verb"),
    (r"\bguarantees?\b", "over-claim verb"),
    (r"\bIn the spirit of\b", "informal filler"),
    (r"\bseamless", "AI vocab"),
    (r"\brobustl", "AI vocab"),
    (r"\bCrucially\b", "boilerplate emphasis"),
    (r"\bnotably\b", "boilerplate emphasis"),
    (r"\bcritical\b", "hype-ish adjective"),
    (r"\bcomprehensive\b", "empty intensifier"),
    (r"\bextensive\b", "empty intensifier"),
    (r"\bstrong performance\b", "vague magnitude"),
]
for fn in TARGETS:
    p = sec/fn
    raw = p.read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"(?<!\\)%.*", "", raw)
    lines = clean.split("\n")
    for ln, line in enumerate(lines, 1):
        for pat, why in CURATED:
            for m in re.finditer(pat, line, re.I):
                i = max(0, m.start()-90)
                frag = line[i:m.end()+110].strip()
                print(f"  {fn}:{ln}  [{why}]  ...{frag}...")
