import pathlib

base = pathlib.Path(r"E:\work\research-few-shot")
txt = (base / "scratchpad/paper.txt").read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")

for i in (0, 1, 2, 14, 15, 20, 21, 22):
    p = pages[i]
    lines = [l.rstrip() for l in p.split("\n")]
    lines = [l for l in lines if l.strip()]
    print(f"\n{'='*70}\nPHYSICAL PAGE {i+1}  ({len(lines)} non-empty lines)")
    print("  FIRST 3:", lines[:3])
    print("  LAST 3 :", lines[-3:])
