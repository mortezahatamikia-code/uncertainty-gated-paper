import re, pathlib
root = pathlib.Path(r"E:\work\research-few-shot")
CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
key = "hughes2015plantvillage"
for p in root.rglob("*.tex"):
    s = str(p).replace("\\", "/")
    if any(x in s for x in ("/node_modules/", "/.git/", "/build/", "/scratchpad/")):
        continue
    try:
        t = p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    t2 = re.sub(r"(?<!\\)%.*", "", t)
    for m in CITE_RE.finditer(t2):
        ks = [x.strip() for x in m.group(1).split(",")]
        if key in ks:
            ln = t2[:m.start()].count("\n") + 1
            print(f"{p.relative_to(root)}:{ln}  {m.group(0)}")
