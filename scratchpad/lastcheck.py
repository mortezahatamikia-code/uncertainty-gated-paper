import pathlib, json, re

base = pathlib.Path(r"E:\work\research-few-shot")
for tg in ["52.38", "54.37", "61.6", "97.36"]:
    hits = []
    for p in base.glob("experiments/**/*.json"):
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if tg in t:
            hits.append(str(p.relative_to(base)))
    print(f"{tg}: {hits[:4] if hits else 'NONE'}")

# check README table-number references that the reply claims were removed
rd = (base / "README.md").read_text(encoding="utf-8", errors="replace")
print("\n=== README: any 'Table N' refs? ===")
for ln, l in enumerate(rd.split("\n"), 1):
    if re.search(r"Table\s*\d", l):
        print(f"  {ln}: {l.strip()[:120]}")
print("\n=== README: any .tex mention? ===")
for ln, l in enumerate(rd.split("\n"), 1):
    if ".tex" in l:
        print(f"  {ln}: {l.strip()[:120]}")
print("\n=== README section headings ===")
for ln, l in enumerate(rd.split("\n"), 1):
    if l.startswith("#"):
        print(f"  {ln}: {l.strip()[:110]}")
