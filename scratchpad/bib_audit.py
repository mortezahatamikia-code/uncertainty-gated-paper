import re, pathlib
from collections import Counter

bib = pathlib.Path(r"E:\work\research-few-shot\paper\sections\references.bib").read_text(encoding="utf-8")
entries = re.findall(r"@\w+\{([^,]+),", bib)
years = dict()
for m in re.finditer(r"@\w+\{([^,]+),(.*?)\n\}", bib, re.S):
    k, body = m.group(1), m.group(2)
    y = re.search(r"year\s*=\s*\{?(\d{4})", body)
    years[k.strip()] = int(y.group(1)) if y else None

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
c = Counter()
order = []
for f in sorted(pathlib.Path(r"E:\work\research-few-shot\paper\sections").glob("*.tex")):
    txt = f.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    for m in CITE_RE.finditer(txt):
        for k in m.group(1).split(","):
            k = k.strip()
            if k:
                c[k] += 1
                order.append(k)

print("TOTAL bib entries:", len(entries))
print("CITED unique keys:", len(c))
print("UNCITED (in bib, never cited):", sorted(set(years) - set(c)))
print("CITED but MISSING from bib:", sorted(set(c) - set(years)))
print()
print("Citations per key (count):")
for k, v in sorted(c.items(), key=lambda kv: (years.get(kv[0]) or 0, kv[0])):
    print(f"  {years.get(k)}  {k:28s} {v}")
print()
print("Total \\cite commands:", len(order))
print("Total citation instances:", sum(c.values()))
