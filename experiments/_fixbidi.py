# -*- coding: utf-8 -*-
"""Fix bidi-mirrored parentheses in modifications.tex.

In an RTL paragraph, an ASCII '(' outside \\lr{} is mirrored to ')' at render
time, so a parenthetical whose content is Latin collapses into ")text(". The fix
is to put the whole parenthetical inside \\lr{...} so the bidi algorithm treats
it as one LTR run.
"""
import re
from pathlib import Path

P = Path(r'D:\Research\uncertainty-gated-paper\modifications.tex')
src = P.read_text(encoding='utf-8')

# (a) header pattern:  (\lr{X})  ->  \lr{(X)}
pat_a = re.compile(r'\((\\lr\{[^{}]*\})\)')
# (b) parenthetical whose content is pure ASCII Latin (allowed inner \lr-free)
pat_b = re.compile(r'\(([A-Za-z0-9$\\.,;\' +\-]{1,60})\)')

n_a = n_b = 0
new = src

def repl_a(m):
    global n_a
    n_a += 1
    return r'\lr{(' + m.group(1)[4:-1] + r')}'

new = pat_a.sub(repl_a, new)

for m in list(pat_b.finditer(new)):
    inner = m.group(1)
    if inner.strip() == '':
        continue
    # skip if already inside an \lr{...} (check preceding text for unclosed \lr{)
    start = m.start()
    prefix = new[:start]
    if prefix.rfind(r'\lr{') > prefix.rfind('}'):
        continue
    n_b += 1
    new = new[:m.start()] + r'\lr{(' + inner + r')}' + new[m.end():]

P.write_text(new, encoding='utf-8')
print(f"header-form fixes: {n_a}   latin-paren fixes: {n_b}")
