import pathlib
base = pathlib.Path(r"E:\work\research-few-shot\experiments")
targets = ["59.78", "31.56", "4.09", "101.91", "131.46", "160.24", "88.45", "93.42", "9.12", "6.83"]
for t in targets:
    hits = []
    for f in base.rglob("*.json"):
        try:
            s = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        if t in s:
            hits.append(f.name)
    print(f"{t:8s} -> {hits if hits else 'NOT FOUND in any experiments/*.json'}")
