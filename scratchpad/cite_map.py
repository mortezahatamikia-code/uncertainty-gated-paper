import re, json, sys
from pathlib import Path

def split_sentences(text):
    text = re.sub(r"(?<!\\)%.*", "", text)
    parts = re.split(r"(?<=[.;:])\s+", text)
    return parts

CITE_RE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]*)\}")

def collect(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    records = {}
    for s in split_sentences(text):
        for m in CITE_RE.finditer(s):
            for k in m.group(1).split(","):
                k = k.strip()
                if k:
                    records.setdefault(k, []).append({"file": Path(path).name, "sentence": re.sub(r"\s+", " ", s).strip()})
    return records

if __name__ == "__main__":
    base = Path(sys.argv[1])
    all_rec = {}
    for f in sorted(base.glob("*.tex")):
        for k, v in collect(f).items():
            all_rec.setdefault(k, []).extend(v)
    Path(sys.argv[2]).write_text(json.dumps(all_rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(all_rec)} keys -> {sys.argv[2]}")
