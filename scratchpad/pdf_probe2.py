import pathlib, unicodedata, re

base = pathlib.Path(r"E:\work\research-few-shot")
raw = (base / "scratchpad/mod_pdf.txt").read_text(encoding="utf-8", errors="replace")

# NFKC maps Arabic presentation forms back to base letters
norm = unicodedata.normalize("NFKC", raw)
norm = norm.replace("\u200c", "").replace("\u200f", "").replace("\u200e", "")
# normalize Persian/Arabic digits -> ASCII
digmap = {"۰":"0","۱":"1","۲":"2","۳":"3","۴":"4","۵":"5","۶":"6","۷":"7","۸":"8","۹":"9",
          "٠":"0","١":"1","٢":"2","٣":"3","٤":"4","٥":"5","٦":"6","٧":"7","٨":"8","٩":"9",
          "٫":".", "،":","}
for k, v in digmap.items():
    norm = norm.replace(k, v)
norm = re.sub(r"[ \t]+", " ", norm)
pages = norm.split("\f")

out = [f"PDF pages: {len(pages)}", ""]
out.append("=== numbers: where do they appear? ===")
for needle in ["149.84", "97.36", "3.33", "61.60", "2.99", "97.95", "97.93", "84.94", "0.058", "0.16", "0.036"]:
    hits = [i+1 for i, p in enumerate(pages) if needle in p]
    out.append(f"  {needle:<8} -> {hits if hits else 'ABSENT'}")

out.append("")
out.append("=== context for the numbers that should only be in critique quotes ===")
for needle in ["149.84", "97.36", "3.33"]:
    for i, p in enumerate(pages):
        idx = p.find(needle)
        if idx >= 0:
            seg = re.sub(r"\s+", " ", p[max(0, idx-220):idx+140])
            out.append(f"\n  [{needle}] page {i+1}:\n    {seg}")

out.append("")
out.append("=== key phrases (normalized) ===")
for label, needle in [
    ("OLD heading 'برتری قطعی در بنچمارک'", "برتری قطعی در بنچمارک"),
    ("NEW heading 'عملکرد در بنچمارک'", "عملکرد در بنچمارک استاندارد"),
    ("wrong claim 'هیچ شاخص'", "هیچ شاخص"),
    ("ECE exception 'تنها استثنا'", "تنها استثنا"),
    ("win dist '۲۷ برد'", "27 برد"),
    ("AURC defence 'پنهان نمی'", "پنهان نمی"),
    ("AURC 2.99 fix", "2.99"),
    ("README title", "Gradient-Free Cascades"),
    ("removed 61.60 claim", "61.60"),
]:
    hits = [i+1 for i, p in enumerate(pages) if needle in p]
    out.append(f"  {label:<42} -> {hits if hits else 'ABSENT'}")

pathlib.Path(base / "scratchpad/probe2.txt").write_text("\n".join(out), encoding="utf-8")
print("ok")
