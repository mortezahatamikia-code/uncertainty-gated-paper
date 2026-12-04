import re, pathlib

tex = pathlib.Path(r"E:\work\research-few-shot\paper\sections\05_results.tex").read_text(encoding="utf-8")
stripped = re.sub(r"\\textbf\{([^}]*)\}", r"\1", tex)
stripped = re.sub(r"\\underline\{([^}]*)\}", r"\1", stripped)

rows = [
    r"96.09$\pm$1.21 & 97.98$\pm$0.47",
    r"95.99$\pm$1.26 & 97.93$\pm$0.39",
]
for r in rows:
    print(("OK   " if r in stripped else "FAIL ") + r)

print("\n--- actual v=8 and geo lines ---")
for ln in stripped.split("\n"):
    if "96.09" in ln or "95.99" in ln:
        print(ln.strip()[:170])
