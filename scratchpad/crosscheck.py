import re, pathlib

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")

print("### A. 96.12 vs 96.09 (batchsize table vs aug table)")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "96.12" in l or "96.09" in l or "96.38" in l:
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:190]}")

print("\n### B. 52.38 / 56.35 (27-way values)")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "52.38" in l or "56.35" in l or "50.79" in l or "65.48" in l:
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:190]}")

print("\n### C. 12.5 ms saving claim vs 164.52-152.01")
print(f"  164.52 - 152.01 = {164.52-152.01:.2f} ms")
print(f"  145.37 (device) - 152.01 = {145.37-152.01:.2f} ms")

print("\n### D. where 145.37 and 18.00% fast-exit appear")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "145.37" in l or "18.00" in l:
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:230]}")

print("\n### E. 22.0 / 22.8 / 85.3 / 107.3 MB")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if re.search(r"(22\.0|22\.8|85\.3|107\.3|430)\s*(MB|MiB|\\,MB)", l):
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:200]}")

print("\n### F. 533.99 / 0.53 s")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "533.99" in l or "0.53" in l:
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:190]}")

print("\n### G. 88.06 / 8.0 s")
for f in sec.glob("*.tex"):
    for ln, l in enumerate(f.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if "88.06" in l or "8.0\\,s" in l or "8.0 s" in l:
            print(f"  {f.name}:{ln}  {re.sub(r'\\s+',' ',l).strip()[:190]}")
