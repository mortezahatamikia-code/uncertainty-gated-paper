import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
texts = {f.name: f.read_text(encoding="utf-8", errors="replace") for f in sec.glob("*.tex")}

print("### PlantDoc accuracy mentions across paper (all values)")
pat = re.compile(r"(\d{2}\.\d{1,2})\\?%")
for name, t in texts.items():
    for ln, l in enumerate(t.split("\n"), 1):
        if "PlantDoc" in l or "plantdoc" in l:
            for m in pat.finditer(l):
                s = re.sub(r"\s+", " ", l).strip()
                print(f"  {name}:{ln}  {m.group(1)}%   ...{s[max(0,m.start()-90):m.end()+70]}...")

print("\n\n### PlantVillage accuracy mentions")
for name, t in texts.items():
    for ln, l in enumerate(t.split("\n"), 1):
        if "PlantVillage" in l and pat.search(l):
            s = re.sub(r"\s+", " ", l).strip()
            print(f"  {name}:{ln}  {s[:200]}")
