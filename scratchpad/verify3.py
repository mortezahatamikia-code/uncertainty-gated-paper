import re, pathlib, json

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
res = (sec / "05_results.tex").read_text(encoding="utf-8")
intro = (sec / "01_introduction.tex").read_text(encoding="utf-8")

print("=== 1. batch-size table now carries std? ===")
for ln in res.split("\n"):
    if "93.12" in ln or "86.50" in ln or "96.38" in ln:
        print("  " + ln.strip()[:130])

print("\n=== 2. caption/note say 8 episodes? ===")
for ln in res.split("\n"):
    if "8 paired episodes" in ln:
        print("  " + ln.strip()[:230])

print("\n=== 3. 152.01 labelled as weighted mean? ===")
for ln in res.split("\n"):
    if "152.01" in ln and ("weight" in ln or "mean of" in ln):
        i = ln.find("152.01")
        print("  ..." + ln[max(0,i-190):i+120].strip() + "...")

print("\n=== 4. 500 MB removed from intro? ===")
print("  intro contains '500':", "500" in intro)
for ln in intro.split("\n"):
    if "25\\,MB" in ln or "under 25" in ln:
        i = ln.find("25\\,MB")
        print("  ..." + ln[max(0,i-160):i+80].strip() + "...")

print("\n=== 5. 500 MB still in results (legitimate RAM measurement)? ===")
for ln in res.split("\n"):
    if "500" in ln and "MB" in ln:
        i = ln.find("500")
        print("  ..." + ln[max(0,i-130):i+110].strip() + "...")

print("\n=== 6. 'memory footprint (<500 MB PSS)' gone from contributions? ===")
print("  present:", "<500" in intro)
