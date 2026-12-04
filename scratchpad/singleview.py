import pathlib, re

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

print("=== captions/notes that mention single-view ===")
for p in sec.glob("*.tex"):
    t = p.read_text(encoding="utf-8", errors="replace")
    for ln, l in enumerate(t.split("\n"), 1):
        if "single-view" in l or "single view" in l:
            print(f"  {p.name}:{ln} {re.sub(r'\\s+',' ',l).strip()[:190]}")

print("\n=== Tables 3 & 4 full caption + note ===")
t = (sec / "05_results.tex").read_text(encoding="utf-8")
lines = t.split("\n")
for target in ("tab:comparative", "tab:fair_baselines"):
    idx = next(i for i, l in enumerate(lines) if target in l)
    print(f"\n--- {target} (line {idx+1}) ---")
    for l in lines[max(0, idx-3):idx+28]:
        if l.strip():
            print("   " + re.sub(r"\s+", " ", l).strip()[:200])
