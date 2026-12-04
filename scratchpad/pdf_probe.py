import pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
txt = (base / "scratchpad/mod_pdf.txt").read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")
out = []
out.append(f"pages={len(pages)}")

for i, p in enumerate(pages):
    for needle in ("149.84", "97.36", "3.33", "61.60"):
        idx = p.find(needle)
        if idx >= 0:
            out.append(f"\n--- page {i+1} has '{needle}' ---")
            out.append(repr(p[max(0, idx-300):idx+200]))

out.append("\n\n=== page1 first 400 ===")
out.append(repr(pages[0][:400]))
out.append("\n\n=== page2 first 400 ===")
out.append(repr(pages[1][:400]) if len(pages) > 1 else "n/a")

pathlib.Path(base / "scratchpad/probe_out.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")
