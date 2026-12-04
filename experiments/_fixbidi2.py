# -*- coding: utf-8 -*-
"""Convert (\lr{X}) -> \lr{(X)} only. Narrow, safe rule.

An RTL paragraph mirrors an ASCII '(' at the run level; wrapping the whole
parenthetical in \\lr{} keeps it one LTR run and prevents the collapse.
This pattern is unambiguous: it only matches a parenthetical whose entire
content is a single \\lr{...} group.
"""
import re
from pathlib import Path

P = Path(r'D:\Research\uncertainty-gated-paper\modifications.tex')
src = P.read_text(encoding='utf-8')

# (\lr{...})  ->  \lr{(...)}
pat = re.compile(r'\((\\lr\{[^{}]*\})\)')
n = 0
def repl(m):
    global n
    n += 1
    inner = m.group(1)[4:-1]          # strip \lr{ and }
    return r'\lr{(' + inner + r')}'

new = pat.sub(repl, src)
P.write_text(new, encoding='utf-8')
print(f"converted: {n}")
