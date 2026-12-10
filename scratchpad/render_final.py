import subprocess, pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
pdf = base / "paper/sections/main_eaai_elsarticle.pdf"
out = base / "scratchpad/paper_final.txt"
subprocess.run(["pdftotext", "-layout", str(pdf), str(out)], check=True)
txt = out.read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")

acc = []
for n in (6, 7, 11):
    pat = f"Table {n}:"
    for i, p in enumerate(pages):
        idx = p.find(pat)
        if idx >= 0:
            acc.append(f"\n===== Table {n} (PDF page {i+1}) =====")
            acc.append(p[idx:idx + 800])
            break

acc.append("\n\n=== any 'fixed support' left? ===")
acc.append("YES" if "fixed-support" in txt or "fixed support" in txt else "NO")
pathlib.Path(base / "scratchpad/final_render.txt").write_text("\n".join(acc), encoding="utf-8")
print("ok")
