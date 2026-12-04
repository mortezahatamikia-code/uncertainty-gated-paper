import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

print("=== A. any Remaining 'constant 96.12' wording? ===")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "constant 96.12" in l:
            print(f"  STILL: {f.name}:{ln}")

print("\n=== B. 96.12 vs 96.09 — do both still exist with distinct contexts? ===")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "96.12" in l or "96.09" in l:
            tag = "96.12" if "96.12" in l else "96.09"
            ctx = re.sub(r"\s+", " ", l).strip()
            i = ctx.find(tag)
            print(f"  {f.name}:{ln} [{tag}] ...{ctx[max(0,i-85):i+85]}...")

print("\n=== C. does the paper claim 152.01 is 'measured' anywhere? ===")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "152.01" in l or "152.0" in l:
            ctx = re.sub(r"\s+", " ", l).strip()
            i = ctx.find("152.0")
            print(f"  {f.name}:{ln}  ...{ctx[max(0,i-100):i+110]}...")

print("\n=== D. 'under 25 MB' vs '22.8' consistency ===")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "22.8" in l or "25\\,MB" in l:
            ctx = re.sub(r"\s+", " ", l).strip()
            print(f"  {f.name}:{ln}  {ctx[:140]}")
