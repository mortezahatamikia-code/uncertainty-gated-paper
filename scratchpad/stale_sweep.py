import pathlib, re

sec = pathlib.Path(r"E:\work\research-few-shot\paper\sections")
files = {p.name: p.read_text(encoding="utf-8", errors="replace").split("\n")
         for p in sec.glob("*.tex") if p.name != "main_eaai_elsarticle.tex"}

# numbers/claims from the PREVIOUS version that must not survive
old = {
    "0.53": "old solve time (new: 0.34)",
    "533.99": "old solve ms (new: 341.32)",
    "88.06": "old extraction s (new: 82.36)",
    "88,055.60": "old extraction ms (new: 82,361.10)",
    "59.78": "old Tier-1 ms (new: 45.95)",
    "164.52": "old Tier-2 ms (new: 128.75)",
    "97.95": "old monolithic acc (new: 96.78)",
    "97.93": "old cascade acc (new: 96.72)",
    "97.41": "old single-view trans (new: 96.52)",
    "95.08": "old single-view ind (new: 95.14)",
    "84.94": "old PlantDoc (new: 84.91/84.13)",
    "152.01": "old stream latency (new: 88.12)",
    "11.95": "old fast-exit (new: 49.07)",
    "88.05": "old escalation (new: 50.93)",
    "196.36": "old p95 (new: 144.10)",
    "145.37": "old cascade e2e (new: 114.17)",
    "4.26": "old sustained FPS (new: 5.31)",
    "16.7": "old burst FPS (new: 21.76)",
    "6.6": "old cascade FPS (new: 11.35)",
    "26.36": "old p95 excursion",
    "497.45": "old PSS (new: 489.88)",
    "246": "old dedup leaf count (new: 225)",
    "896": "joint dim language (new: split 384+512)",
    "0.35": "old tau (new: 0.90)",
    "9.58": "old static ECE (new: 9.23)",
    "23.30": "old trans ECE (new: 25.52)",
    "58.40": "old 27-way acc (new: 57.25)",
    "57.45": "old static 27-way (new: 57.29)",
    "2.72": "old FNR (new: 1.58)",
    "3.44": "old static FNR (new: 3.97)",
    "0.072": "old rho", "9.6": "old kappa", "1.6": "old kappa",
    "0.229": "old rho geometric", "0.258": "old rho v8",
    "1.4\\\\times10": "old kappa",
}

print("=== STALE-NUMBER SWEEP ===")
found_any = False
for tg, why in old.items():
    hits = []
    for fname, lines in files.items():
        for ln, l in enumerate(lines, 1):
            if tg in l:
                hits.append((fname, ln, l.strip()[:120]))
    if hits:
        found_any = True
        print(f"\n### '{tg}'  [{why}]  {len(hits)} hit(s)")
        for fname, ln, l in hits[:8]:
            print(f"   {fname}:{ln}  {l}")
if not found_any:
    print("clean")
