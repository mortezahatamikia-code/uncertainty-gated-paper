import pathlib, re

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
files = {p.name: p.read_text(encoding="utf-8", errors="replace").split("\n") for p in sec.glob("*.tex") if p.name != "main_eaai_elsarticle.tex"}

targets = [
    "84.94", "85.75", "84.80", "83.44", "84.30", "85.64", "84.49",
    "0.036", "27", "13", "0.14",
    "58.40", "57.45", "0.075", "58.50", "56.43", "8.78", "2.72", "3.44", "0.0015",
    "9.58", "23.30",
    "196.36", "149.84", "152.0", "145.37", "4.26", "26.36", "2.6--5.3",
    "533.99", "88.06", "8.0\\\\,s", "0.53",
    "99.4", "1.86", "6.98", "161", "53.25", "52.26", "1.50",
    "71.4", "0.70", "61.60",
    "3.33", "32.89", "1.24", "0.337", "0.181", "29.98", "0.26",
    "0.096", "0.079", "0.17", "0.032", "0.034", "10.13", "25.83", "0.229",
    "59.19", "56.95", "58.14", "2922", "2{,}922",
    "97.95", "97.93", "0.60", "0.0039", "12.5", "97.41", "97.36", "97.37",
    "0.072", "9.6", "97.01", "1.6", "0.229", "97.92", "97.96", "429",
]

seen = set()
for t in targets:
    if t in seen:
        continue
    seen.add(t)
    hits = []
    for fname, lines in files.items():
        for ln, l in enumerate(lines, 1):
            if t in l:
                hits.append((fname, ln, re.sub(r"\s+", " ", l).strip()))
    if not hits:
        print(f"\n### {t}  --> NOT FOUND")
    else:
        print(f"\n### {t}  ({len(hits)} hits)")
        for fname, ln, l in hits[:6]:
            i = l.find(t)
            print(f"  {fname}:{ln}  ...{l[max(0,i-110):i+110]}...")
