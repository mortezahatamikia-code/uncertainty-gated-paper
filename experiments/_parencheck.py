import subprocess, re

PDF = r'D:\Research\uncertainty-gated-paper\modifications.pdf'
proc = subprocess.run(['pdftotext', '-enc', 'UTF-8', PDF, '-'],
                      capture_output=True, text=True, encoding='utf-8', errors='replace')
pages = proc.stdout.split('\f')
out = []

# A reversed paren shows up as ')Latin' where Latin is a word, or '(فارسی'
suspicious = 0
for i, p in enumerate(pages, 1):
    for line in p.splitlines():
        s = line.strip()
        if not s:
            continue
        # ')Word' at start of a run with no matching '(' before it
        if re.search(r'\)\s?[A-Za-z]{3,}', s) and not re.search(r'\([^)]*\)', s):
            out.append(f"p{i} UNBALANCED: {s[:110]}")
            suspicious += 1
        # ':(text)' pattern
        if re.search(r':\s?\(', s):
            out.append(f"p{i} COLON-PAREN: {s[:110]}")
            suspicious += 1

out.insert(0, f"pages={len(pages)} suspicious={suspicious}")
open(r'D:\Research\uncertainty-gated-paper\experiments\PARENCHECK.txt','w',encoding='utf-8').write("\n".join(out))
print("\n".join(out[:40]))
