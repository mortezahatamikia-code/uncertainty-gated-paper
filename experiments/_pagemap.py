import re, subprocess, sys

PDF = r'D:\Research\uncertainty-gated-paper\paper\sections\main_eaai_elsarticle.pdf'
out = []
page = 0
proc = subprocess.run(['pdftotext', '-enc', 'UTF-8', PDF, '-'],
                      capture_output=True, text=True, encoding='utf-8', errors='replace')
for chunk in proc.stdout.split('\f'):
    page += 1
    for line in chunk.splitlines():
        s = line.strip()
        # section heads
        m = re.match(r'^(\d+(?:\.\d+)?)\.?\s+[A-Z][A-Za-z]', s)
        if re.match(r'^(\d+\.)\s+[A-Z]', s) and len(s) < 90:
            out.append(f"p{page:3d}  HEAD  {s}")
        elif re.match(r'^(\d+\.\d+)\.\s+[A-Z]', s) and len(s) < 90:
            out.append(f"p{page:3d}  SUB   {s}")
        if s.startswith('Table ') and ':' in s:
            out.append(f"p{page:3d}  TABLE {s[:80]}")
        if s.startswith('Fig. ') and ':' in s:
            out.append(f"p{page:3d}  FIG   {s[:80]}")
        if s.startswith('Appendix ') and len(s) < 90:
            out.append(f"p{page:3d}  APPX  {s}")

open(r'D:\Research\uncertainty-gated-paper\experiments\PAGEMAP.txt', 'w', encoding='utf-8').write("\n".join(out))
print("pages:", page)
