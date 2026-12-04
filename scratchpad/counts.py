import re, pathlib
from collections import Counter

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

def counts(base):
    c = Counter()
    for f in sorted(pathlib.Path(base).glob("*.tex")):
        txt = f.read_text(encoding="utf-8", errors="replace")
        txt = re.sub(r"(?<!\\)%.*", "", txt)
        for m in CITE_RE.finditer(txt):
            for k in m.group(1).split(","):
                k = k.strip()
                if k:
                    c[k] += 1
    return c

o = counts(r"E:\work\research-few-shot\scratchpad\old_sections")
n = counts(r"E:\work\research-few-shot\paper\sections")
keys = sorted(set(o) | set(n))
print(f"{'key':32s} old new")
for k in keys:
    if o.get(k, 0) != n.get(k, 0):
        print(f"{k:32s} {o.get(k,0):3d} {n.get(k,0):3d}")
