import pathlib, re

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
aux = (sec / "main_eaai_elsarticle.aux").read_text(encoding="utf-8", errors="replace")

labels = {}
for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{(\d+)\}", aux):
    labels[m.group(1)] = (m.group(2), m.group(3))

captions = {}
for p in sec.glob("*.tex"):
    if p.name == "main_eaai_elsarticle.tex":
        continue
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\caption\{((?:[^{}]|\{[^{}]*\})*)\}\s*\n\s*\\label\{([^}]+)\}", t):
        captions[m.group(2)] = (p.name, re.sub(r"\s+", " ", m.group(1)).strip())

def keynum(n):
    n = n.replace("Appendix~", "").replace("A.", "")
    try:
        return float(n)
    except Exception:
        return 0

print("=== TABLES (new build) ===")
for lab, (num, page) in sorted([x for x in labels.items() if x[0].startswith("tab:")],
                               key=lambda x: (not x[1][0].startswith("A"), keynum(x[1][0]))):
    cap = captions.get(lab)
    print(f"  T{num:<6} p.{page:<3} {lab:<34} {(cap[0] + ': ' + cap[1][:70]) if cap else ''}")

print("\n=== SECTIONS ===")
for lab, (num, page) in sorted([x for x in labels.items() if x[0].startswith(("sec:", "app:"))],
                               key=lambda x: keynum(x[1][0])):
    print(f"  {num:<14} p.{page:<3} {lab}")

print("\n=== EQUATIONS ===")
for lab, (num, page) in sorted([x for x in labels.items() if x[0].startswith("eq:")], key=lambda x: keynum(x[1][0])):
    print(f"  eq{num:<5} p.{page:<3} {lab}")
