import re, json, pathlib

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

def cites(path):
    txt = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    return [k.strip() for m in CITE_RE.finditer(txt) for k in m.group(1).split(",") if k.strip()]

old_dir = pathlib.Path(r"E:\work\research-few-shot\scratchpad\old_sections")
new_dir = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

for f in sorted(old_dir.glob("*.tex")):
    nf = new_dir / f.name
    if not nf.exists():
        print(f"MISSING NEW: {f.name}")
        continue
    o, n = cites(f), cites(nf)
    if sorted(o) != sorted(n):
        print(f"\n### {f.name}")
        print(f"  old count={len(o)} new count={len(n)}")
        from collections import Counter
        co, cn = Counter(o), Counter(n)
        added = sorted((cn - co).elements())
        removed = sorted((co - cn).elements())
        print(f"  ADDED cites: {added}")
        print(f"  REMOVED cites: {removed}")
