import re, pathlib
from collections import Counter

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
CITE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

c = Counter()
locs = {}
for p in sorted(sec.glob("*.tex")):
    t = re.sub(r"(?<!\\)%.*", "", p.read_text(encoding="utf-8", errors="replace"))
    for m in CITE.finditer(t):
        ln = t[:m.start()].count("\n") + 1
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                c[k] += 1
                locs.setdefault(k, []).append(f"{p.name}:{ln}")

for k in ("oquab2023dinov2", "stevens2024bioclip"):
    print(f"{k}: {c[k]} citations")
    for loc in locs[k]:
        print(f"    {loc}")
