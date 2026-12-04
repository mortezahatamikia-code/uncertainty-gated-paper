import re, pathlib
from collections import Counter

root = pathlib.Path(r"E:\work\research-few-shot")
bib_path = root / "paper" / "sections" / "references.bib"
bib = bib_path.read_text(encoding="utf-8")

keys = []
for m in re.finditer(r"@\w+\{([^,]+),", bib):
    keys.append(m.group(1).strip())

print(f"bib entries: {len(keys)}")

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

# scan ALL tex files in repo (excluding build dirs), plus other reference bibs
tex_files = []
for p in root.rglob("*.tex"):
    s = str(p).replace("\\", "/")
    if any(x in s for x in ("/node_modules/", "/.git/", "/build/", "/android_app/")):
        continue
    tex_files.append(p)

print(f"tex files scanned: {len(tex_files)}")

used = Counter()
used_in = {}
for p in tex_files:
    try:
        t = p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    t = re.sub(r"(?<!\\)%.*", "", t)
    for m in CITE_RE.finditer(t):
        for k in m.group(1).split(","):
            k = k.strip()
            if k in keys:
                used[k] += 1
                used_in.setdefault(k, set()).add(str(p.relative_to(root)))

unused = [k for k in keys if k not in used]
print(f"\nUNUSED IN ANY .tex IN REPO: {unused}")
print(f"\nused count: {len(used)} / {len(keys)}")
for k in unused:
    print(f"  -> {k}")
