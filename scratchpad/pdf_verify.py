import subprocess, pathlib, re

base = pathlib.Path(r"E:\work\research-few-shot")
out = base / "scratchpad/mod_pdf.txt"
subprocess.run(["pdftotext", "-layout", str(base / "modifications.pdf"), str(out)], check=True)
txt = out.read_text(encoding="utf-8", errors="replace")
pages = txt.split("\f")

lines = []
lines.append(f"PDF pages: {len(pages)}")

checks = [
    ("OLD 'برتری قطعی' as HEADING (must be ABSENT)", "برتری قطعی در بنچمارک"),
    ("NEW heading 'عملکرد در بنچمارک'", "عملکرد در بنچمارک استاندارد"),
    ("NEW 'هیچ شاخص' (should be ABSENT - was wrong)", "هیچ شاخص"),
    ("NEW ECE exception clause", "تنها استثنا"),
    ("NEW t-test 0.058 disclosure", "0.058"),
    ("NEW win distribution 27/10/13", "۲۷ برد"),
    ("AURC defence sentence (must be ABSENT)", "پنهان نمی"),
    ("AURC 2.99 correction kept", "۲٫۹۹"),
    ("stale 149.84 (must be ABSENT)", "۱۴۹٫۸۴"),
    ("stale 97.36 (must be ABSENT)", "۹۷٫۳۶"),
    ("stale 3.33 (must be ABSENT)", "۳٫۳۳"),
    ("page ref 5 (Eq.3)", "صفحه ۵"),
    ("page ref 21 (Tables 12-13)", "صفحه ۲۱"),
    ("page ref 32 (Table A.23)", "صفحه ۳۲"),
    ("README title fix", "Gradient-Free Cascades"),
    ("removed '60ms fast-exit' claim", "۶۱٫۶۰"),
]

for label, needle in checks:
    hits = [i + 1 for i, p in enumerate(pages) if needle in p]
    status = f"pages {hits}" if hits else "ABSENT"
    lines.append(f"  {label:<52} -> {status}")

pathlib.Path(base / "scratchpad/mod_pdf_check.txt").write_text("\n".join(lines), encoding="utf-8")
print("done")
