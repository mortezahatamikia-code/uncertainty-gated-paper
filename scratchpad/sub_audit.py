import re, pathlib

CITE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
p = pathlib.Path(r"E:\work\research-few-shot\submission_eaai\main_anonymized.tex")
raw = p.read_text(encoding="utf-8", errors="replace")
clean = re.sub(r"(?<!\\)%.*", "", raw)

# bib keys actually used
used = set()
for m in CITE.finditer(clean):
    for k in m.group(1).split(","):
        used.add(k.strip())

bib = pathlib.Path(r"E:\work\research-few-shot\submission_eaai\references.bib").read_text(encoding="utf-8")
bibkeys = [m.group(1).strip() for m in re.finditer(r"@\w+\{([^,]+),", bib)]
print(f"submission bib entries: {len(bibkeys)} | distinct cited: {len(used)}")
print("bib entries never cited:", [k for k in bibkeys if k not in used])
print("cited but missing from bib:", [k for k in used if k not in bibkeys])

# uncited model mentions
models = {
    "DINOv2": "oquab2023dinov2",
    "BioCLIP": "stevens2024bioclip",
    "LaplacianShot": "ziko2020laplacian",
    "Tip-Adapter": "zhang2022tip",
}
print("\n=== model mentions WITHOUT a cite in the same 90 chars ===")
for ln, line in enumerate(clean.split("\n"), 1):
    if line.count("&") >= 2:
        continue
    for name, key in models.items():
        for m in re.finditer(re.escape(name), line):
            after = line[m.end():m.end()+90]
            if not CITE.search(after):
                has = "CITED-ELSEWHERE" if key in used else "NEVER-CITED"
                ctx = line[max(0, m.start()-60):m.end()+90]
                print(f"  {ln:4d} [{has}] {name}: ...{ctx.strip()[:150]}...")
