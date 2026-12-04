import json, pathlib, difflib, sys

base = pathlib.Path(r"E:\work\research-few-shot\scratchpad")
old = json.loads((base / "cites_old.json").read_text(encoding="utf-8"))
new = json.loads((base / "cites_new.json").read_text(encoding="utf-8"))

added = sorted(set(new) - set(old))
removed = sorted(set(old) - set(new))
common = sorted(set(old) & set(new))

print("=== ADDED REFERENCES ===")
for k in added:
    print(f"\n[{k}]")
    for r in new[k]:
        print(f"  ({r['file']}) {r['sentence']}")

print("\n=== REMOVED REFERENCES ===")
for k in removed:
    print(f"\n[{k}]")
    for r in old[k]:
        print(f"  ({r['file']}) {r['sentence']}")

print("\n\n=== CHANGED CONTEXTS (common keys) ===")
for k in common:
    old_s = set(r["sentence"] for r in old[k])
    new_s = set(r["sentence"] for r in new[k])
    if old_s != new_s:
        print(f"\n--- [{k}] ---")
        print("  OLD:")
        for s in old_s:
            print(f"    {s[:400]}")
        print("  NEW:")
        for s in new_s:
            print(f"    {s[:400]}")
