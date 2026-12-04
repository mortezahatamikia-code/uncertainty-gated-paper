import re, pathlib

root = pathlib.Path(r"E:\work\research-few-shot")
sec = root / "paper" / "sections"
bib = (sec / "references.bib").read_text(encoding="utf-8")

bib_keys = [m.group(1).strip() for m in re.finditer(r"@\w+\{([^,]+),", bib)]
CITE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

cited = {}
for p in sorted(sec.glob("*.tex")):
    t = re.sub(r"(?<!\\)%.*", "", p.read_text(encoding="utf-8", errors="replace"))
    for m in CITE.finditer(t):
        ln = t[:m.start()].count("\n") + 1
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                cited.setdefault(k, []).append((p.name, ln, m.group(0)))

print("=== DIRECTION 1: bib entries never cited (remove from .bib) ===")
unused = [k for k in bib_keys if k not in cited]
print(unused if unused else "  none")

print("\n=== DIRECTION 2: cite keys missing from .bib (remove tag from text) ===")
missing = [k for k in cited if k not in bib_keys]
if missing:
    for k in missing:
        for f, ln, cmd in cited[k]:
            print(f"  MISSING {k}: {f}:{ln}  {cmd}")
else:
    print("  none")

print(f"\nbib entries: {len(bib_keys)} | distinct cited: {len(cited)}")
