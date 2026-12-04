import subprocess, re, sys
PDF = r'D:\Research\uncertainty-gated-paper\modifications.pdf'
proc = subprocess.run(['pdftotext', '-enc', 'UTF-8', PDF, '-'],
                      capture_output=True, text=True, encoding='utf-8', errors='replace')
pages = proc.stdout.split('\f')
for i, p in enumerate(pages, 1):
    if 'ﻣﻮرد ۱۰' in p or 'مورد ۱۰' in p:
        print("item10 on pdf page", i)
    if 'ﺟﺪول ۸' in p or 'جدول ۸' in p:
        print("  mentions table 8, page", i)
print("total pages", len(pages))
