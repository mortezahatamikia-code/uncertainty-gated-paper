import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
FILES = ["00_frontmatter.tex","01_introduction.tex","02_related_work.tex",
         "03_problem_formulation.tex","03_methodology.tex","04_experimental_setup.tex",
         "05_results.tex","08_discussion.tex","09_conclusion.tex","10_appendix.tex","11_backmatter.tex"]

# Layer 1 + Layer 2 markers
PATTERNS = {
    "em-dash": r"---|—",
    "significance-hype": r"\b(paves the way|crucial step|pivotal moment|revolutioniz|opens new|sheds light|of paramount|bridges the gap|marking a|testament to)\b",
    "overclaim-verb": r"\b(demonstrat|prove[sd]?\b|establisher|establish\b|confirm|guarantee)\w*",
    "ai-vocab": r"\b(delve|underscor\w*|intricate|tapestry|realm|seamless|showcase|foster\w*|leverage\w*|robustly|crucial\w*|vibrant|rich\b|holistic|paradigm shift)\b",
    "empty-intensifier": r"\b(extensive|comprehensive|thorough|wide range|numerous|various|myriad|plethora)\b",
    "novelty-padding": r"\b(novel|to the best of our knowledge|for the first time|unprecedented)\b",
    "formulaic-opener": r"\b(In recent years|With the rapid development|Despite recent advances|Recently,)\b",
    "boilerplate-emphasis": r"\b(It is worth noting|It should be emphasized|Notably|Importantly|Interestingly)\b",
    "hedge-vague": r"\b(somewhat|relatively|fairly|to some extent|quite|rather)\b",
    "copula-avoid": r"\b(serves as|acts as|functions as)\b",
    "negative-parallel": r"\bnot (just|only|merely)\b[^.]{0,80}\bbut\b",
    "connective-overuse": r"^(Moreover|Furthermore|Additionally|In particular|Consequently|Thus|Therefore),",
}

for fn in FILES:
    p = sec / fn
    if not p.exists(): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"(?<!\\)%.*", "", txt)
    lines = clean.split("\n")
    hits = []
    for ln, line in enumerate(lines, 1):
        for name, pat in PATTERNS.items():
            for m in re.finditer(pat, line, re.I if name not in ("connective-overuse",) else 0):
                hits.append((ln, name, m.group(0), line.strip()[:180]))
    if hits:
        print(f"\n########## {fn} ({len(hits)} hits) ##########")
        for ln, name, frag, ctx in hits:
            print(f"  {ln:4d} [{name}] '{frag}'")
            print(f"        {ctx}")
