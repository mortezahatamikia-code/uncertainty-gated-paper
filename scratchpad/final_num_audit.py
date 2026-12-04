import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
res = sec / "05_results.tex"
tex = res.read_text(encoding="utf-8", errors="replace")

print("### 1. 'transition' / 97.36 references")
for ln, l in enumerate(tex.split("\n"), 1):
    if "97.36" in l:
        print(f"  {ln}: {re.sub(r'\\s+',' ',l).strip()[:200]}")

print("\n### 2. quantized plantdoc tier1 FP32 75.38 vs 84.26")
for ln, l in enumerate(tex.split("\n"), 1):
    if "75.38" in l or "84.26" in l:
        print(f"  {ln}: {re.sub(r'\\s+',' ',l).strip()[:200]}")

print("\n### 3. intro claims vs actual")
intro = (sec / "01_introduction.tex").read_text(encoding="utf-8", errors="replace")
for ln, l in enumerate(intro.split("\n"), 1):
    if re.search(r"\d+\.\d+\\?%|\d+(\.\d+)?\\?,?\\?m?s", l):
        print(f"  {ln}: {re.sub(r'\\s+',' ',l).strip()[:250]}")

print("\n### 4. abstract numbers")
fm = (sec / "00_frontmatter.tex").read_text(encoding="utf-8", errors="replace")
for ln, l in enumerate(fm.split("\n"), 1):
    if re.search(r"\d", l):
        print(f"  {ln}: {re.sub(r'\\s+',' ',l).strip()[:400]}")
