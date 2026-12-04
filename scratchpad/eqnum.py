import pathlib, re, json

base = pathlib.Path(r"E:\work\research-few-shot")
sec = base / "paper/sections"

print("=== 1. 88,055.60 present? ===")
for p in sec.glob("*.tex"):
    for ln, l in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "88,055" in l or "88055" in l or "88{,}055" in l:
            print(f"  {p.name}:{ln} {re.sub(r'\\s+',' ',l).strip()[:200]}")

print("\n=== 2. equation numbers: which eq is the ECE/MCE/Brier block? ===")
# count numbered equations in order across main file include order
main = (sec / "main_eaai_elsarticle.tex").read_text(encoding="utf-8")
order = re.findall(r"\\input\{([^}]+)\}", main)
print("  include order:", order)
n = 0
for f in order:
    path = sec / (f if f.endswith(".tex") else f + ".tex")
    if not path.exists():
        continue
    txt = path.read_text(encoding="utf-8", errors="replace")
    # remove equation* / align* etc (unnumbered)
    for m in re.finditer(r"\\begin\{(equation|align)\}(.*?)\\end\{\1\}", txt, re.S):
        body = m.group(2)
        if "*" in m.group(0)[:12]:
            continue
        # align with \nonumber on all lines => unnumbered; approximate check
        n += 1
        lab = re.search(r"\\label\{(eq:[^}]+)\}", body)
        head = re.sub(r"\s+", " ", body)[:80]
        if "ECE" in body or lab and lab.group(1) in ("eq:constrained_objective",):
            print(f"  eq#{n} in {f} label={lab.group(1) if lab else 'NONE'}")
            print(f"     {head}")
print(f"  TOTAL numbered equations: {n}")

print("\n=== 3. 27-way MCE values ===")
d = json.loads((base / "experiments/paper_rerun/results/plantdoc_27way_30seed_and_cropguided_2026-11-30.json").read_text(encoding="utf-8"))
s = d["plantdoc_27way_30seed"]["summary_252"]
for m in ("static_blend", "fisher_inductive", "fisher_trans_w1", "fisher_trans_w2", "cascaded_w1"):
    v = s[m]
    print(f"  {m:<18} mce={v['mce']['mean']:.2f}±{v['mce']['std']:.2f}  brier={v['brier']['mean']:.3f}  aurc={v['aurc_shannon']['mean']:.2f}")

print("\n=== 4. any 'fast_exit' for PlantDoc 5-way in paper? ===")
for p in sec.glob("*.tex"):
    for ln, l in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "fast-exit" in l.lower() and "plantdoc" in l.lower():
            print(f"  {p.name}:{ln} {re.sub(r'\\s+',' ',l).strip()[:180]}")
