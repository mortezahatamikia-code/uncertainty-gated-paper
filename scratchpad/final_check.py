import pathlib, re, io

p = pathlib.Path(r"E:\work\research-few-shot\modifications.tex")
t = p.read_text(encoding="utf-8")
out = []

out.append("=== stale numbers (should only appear inside critique quotes) ===")
for tg in ["149.84", "97.36", "3.33", "61.60", "97.01", "97.92", "97.96"]:
    hit = False
    for ln, l in enumerate(t.split("\n"), 1):
        if tg in l:
            hit = True
            ok = ("textnaghd" in l) or ("نقد" in l) or ("مربوط به" in l) or ("پیشین" in l)
            out.append(f"  {tg:<8} line {ln}  {'[critique-context OK]' if ok else '*** REVIEW ***'}")
    if not hit:
        out.append(f"  {tg:<8} GONE")

out.append("")
out.append("=== page references present ===")
for m in re.finditer(r"صفحه(?:های|‌های)?\s*([۰-۹]+)(?:\s*(?:و|تا)\s*([۰-۹]+))?", t):
    out.append(f"  {m.group(0).strip()}")

out.append("")
out.append("=== table references present ===")
for m in re.finditer(r"جدول(?:‌های|های)?\s*([۰-۹]+|A\.\d+)(?:\s*تا\s*([۰-۹]+))?", t):
    out.append(f"  {m.group(0).strip()}")

pathlib.Path(r"E:\work\research-few-shot\scratchpad\final_check.txt").write_text("\n".join(out), encoding="utf-8")
print("written")
