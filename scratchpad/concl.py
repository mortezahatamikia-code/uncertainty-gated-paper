import pathlib, re
base = pathlib.Path(r"E:\work\research-few-shot")
txt = (base / "scratchpad/paper.txt").read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")
for needle in ("8. Conclusion", "Conclusion", "Operational Edge Deployment",
               "equal-coverage", "Equal-coverage", "Data availability"):
    hits = [i+1 for i, p in enumerate(pages) if needle in p]
    print(f"  {needle:<32} phys {hits[:5]}")
print("\n--- physical 30 head ---")
print("\n".join([l for l in pages[29].split("\n") if l.strip()][:6]))
print("\n--- physical 31 head ---")
print("\n".join([l for l in pages[30].split("\n") if l.strip()][:6]))
