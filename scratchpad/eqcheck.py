import pathlib, re, json

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

print("=== A. are 52.38 / 54.37 / 97.36 / 149.84 / 3.33 / 61.60 still anywhere? ===")
for tg in ["52.38", "54.37", "97.36", "149.84", "3.33", "61.60", "97.01", "97.92", "97.96"]:
    hits = []
    for p in sec.glob("*.tex"):
        for ln, l in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            if tg in l:
                hits.append(f"{p.name}:{ln}")
    print(f"  {tg:<9} -> {hits if hits else 'GONE'}")

print("\n=== B. ECE / MCE / Brier equation numbers ===")
for p in sec.glob("*.tex"):
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"\\label\{(eq:[^}]+)\}", t):
        pass
    for ln, l in enumerate(t.split("\n"), 1):
        if ("ECE" in l or "MCE" in l or "Brier" in l) and "\\label{eq:" in l:
            print(f"  {p.name}:{ln} {l.strip()[:160]}")
        if "\\begin{equation" in l:
            # look ahead 12 lines for label
            block = "\n".join(t.split("\n")[ln-1:ln+14])
            if any(k in block for k in ("ECE", "MCE", "Brier", "calibration")):
                lab = re.search(r"\\label\{(eq:[^}]+)\}", block)
                print(f"  {p.name}:{ln} eq-block label={lab.group(1) if lab else 'NONE'}")
                print("     " + re.sub(r"\s+", " ", block)[:230])

print("\n=== C. aux: all eq labels in the calibration area ===")
aux = (sec / "main_eaai_elsarticle.aux").read_text(encoding="utf-8", errors="replace")
for m in re.finditer(r"\\newlabel\{(eq:[^}]+)\}\{\{([^}]*)\}\{(\d+)\}", aux):
    print(f"  {m.group(1):<28} num={m.group(2):<5} page={m.group(3)}")

print("\n=== D. 27-way p-values from artifact ===")
d = json.loads((pathlib.Path(r"E:\work\research-few-shot") / "experiments/paper_rerun/results/plantdoc_27way_30seed_and_cropguided_2026-11-30.json").read_text(encoding="utf-8"))
def show(o, pre="", depth=0):
    if depth > 2: return
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict) and depth < 2:
                print("  "*depth + f"{k}:")
                show(v, pre, depth+1)
            elif not isinstance(v, (dict, list)):
                if any(x in k.lower() for x in ("p_", "wins", "losses", "ties", "mean", "diff", "ci95")):
                    print("  "*depth + f"{k} = {v}")
show(d)
