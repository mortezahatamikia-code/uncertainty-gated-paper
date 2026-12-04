import re, json, pathlib, difflib

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")
ABBREV = ["et al.", "e.g.", "i.e.", "vs.", "Sec.", "Fig.", "Eq.", "No.", "cf.", "approx.", "Ref.", "Tab."]

def sentences(path):
    txt = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"(?<!\\)%.*", "", txt)
    # protect abbreviations
    for i, a in enumerate(ABBREV):
        txt = txt.replace(a, a.replace(".", "\x00"))
    raw = re.split(r"(?<=[.!?])\s+", txt)
    out = []
    for s in raw:
        s = s.replace("\x00", ".")
        out.append(s)
    return out

def is_table(s):
    return s.count("&") >= 2 or "\\toprule" in s or "\\midrule" in s

def collect(base):
    rec = {}
    for f in sorted(pathlib.Path(base).glob("*.tex")):
        for s in sentences(f):
            for m in CITE_RE.finditer(s):
                for k in m.group(1).split(","):
                    k = k.strip()
                    if not k:
                        continue
                    rec.setdefault(k, []).append((f.name, re.sub(r"\s+", " ", s).strip()))
    return rec

old = collect(r"E:\work\research-few-shot\scratchpad\old_sections")
new = collect(r"E:\work\research-few-shot\paper\sections")

lines = []
for k in sorted(set(old) | set(new)):
    o = old.get(k, [])
    n = new.get(k, [])
    if not o:
        lines.append(f"\n@@@@ NEW-ONLY KEY: {k}")
        for f, s in n:
            lines.append(f"   [{f}] {s}")
        continue
    if not n:
        lines.append(f"\n@@@@ DELETED KEY: {k}")
        for f, s in o:
            lines.append(f"   [{f}] {s}")
        continue
    oset = sorted(set(s for _, s in o))
    nset = sorted(set(s for _, s in n))
    unmatched_old, unmatched_new = [], []
    used = set()
    for os_ in oset:
        best, bi = 0.0, None
        for i, ns in enumerate(nset):
            r = difflib.SequenceMatcher(None, os_, ns).ratio()
            if r > best:
                best, bi = r, i
        if best >= 0.90:
            used.add(bi)
        else:
            unmatched_old.append((os_, best))
    for i, ns in enumerate(nset):
        if i not in used:
            # check if it's close to any old
            best = max(difflib.SequenceMatcher(None, os_, ns).ratio() for os_ in oset)
            if best < 0.90:
                unmatched_new.append((ns, best))
    if unmatched_old or unmatched_new:
        lines.append(f"\n===== {k} =====")
        for s, r in unmatched_old:
            tag = " [TABLE]" if is_table(s) else ""
            lines.append(f"  OLD (best match {r:.2f}){tag}: {s}")
        for s, r in unmatched_new:
            tag = " [TABLE]" if is_table(s) else ""
            lines.append(f"  NEW (best match {r:.2f}){tag}: {s}")

pathlib.Path(r"E:\work\research-few-shot\scratchpad\report2.txt").write_text("\n".join(lines), encoding="utf-8")
print("written", len(lines), "lines")
