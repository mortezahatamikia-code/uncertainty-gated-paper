import subprocess, pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
pdf = base / "paper/sections/main_eaai_elsarticle.pdf"
out = base / "scratchpad/paper_now.txt"
subprocess.run(["pdftotext", "-layout", str(pdf), str(out)], check=True)
txt = out.read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")

for n in (5, 6, 7, 8, 9, 10, 11):
    pat = f"Table {n}:"
    for i, p in enumerate(pages):
        idx = p.find(pat)
        if idx >= 0:
            seg = re.sub(r"\s+", " ", p[idx:idx + 150])
            print(f"Table {n:>2} -> PDF page {i+1}: {seg}")
            break
    else:
        print(f"Table {n:>2} -> not found as 'Table {n}:'")
