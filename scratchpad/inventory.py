import pathlib, re, json

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

# ---- 1. full table inventory with number + page from aux
aux = (sec / "main_eaai_elsarticle.aux").read_text(encoding="utf-8", errors="replace")
labels = {}
for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{(\d+)\}", aux):
    labels[m.group(1)] = (m.group(2), m.group(3))

captions = {}
for p in sec.glob("*.tex"):
    if p.name == "main_eaai_elsarticle.tex":
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\caption\{((?:[^{}]|\{[^{}]*\})*)\}\s*\n\s*\\label\{([^}]+)\}", txt):
        captions[m.group(2)] = (p.name, re.sub(r"\s+", " ", m.group(1)).strip())

print("=== TABLE INVENTORY (paper, current build) ===")
rows = []
for lab, (num, page) in labels.items():
    if re.match(r"^(tab|sec|app|eq):", lab):
        kind = lab.split(":")[0]
        cap = captions.get(lab)
        rows.append((kind, num, page, lab, cap))
for kind in ("tab", "sec", "app"):
    print(f"\n--- {kind} ---")
    def key(r):
        n = r[1]
        try:
            return float(re.sub(r"[^0-9.]", "", n.split("~")[-1]) or 0)
        except Exception:
            return 0
    for r in sorted([x for x in rows if x[0] == kind], key=key):
        cap = (r[4][0] + ": " + r[4][1][:95]) if r[4] else "(not a table/caption match)"
        print(f"  {r[1]:<8} p.{r[2]:<3} {r[3]:<34} {cap}")

print("\n\n=== does modifications.tex reference any label that no longer exists? ===")
mod = pathlib.Path(r"E:\work\research-few-shot\modifications.tex").read_text(encoding="utf-8", errors="replace")
for lab in sorted(set(re.findall(r"\\(?:ref|eqref)\{([^}]+)\}", mod))):
    print(f"  {lab:<40} {'OK' if lab in labels else 'MISSING IN PAPER'}")
