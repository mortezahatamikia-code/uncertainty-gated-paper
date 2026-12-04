import pathlib, re, json

base = pathlib.Path(r"E:\work\research-few-shot")
targets = ["85.75", "84.30", "84.80", "83.44", "85.64", "84.49", "61.6", "61.60",
           "0.036", "3.33", "97.36", "149.84", "97.37", "56.95", "0.075", "0.0015",
           "8.78", "97.01", "97.92"]

print("=== search ARTIFACTS (experiments/**/*.json) for the disputed numbers ===")
found = {}
for p in base.glob("experiments/**/*.json"):
    try:
        t = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for tg in targets:
        if tg in t:
            found.setdefault(tg, []).append(str(p.relative_to(base)))
for tg in targets:
    print(f"\n{tg}: {found.get(tg, 'NOT IN ANY ARTIFACT')}")
