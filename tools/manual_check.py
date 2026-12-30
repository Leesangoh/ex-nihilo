#!/usr/bin/env python3
"""Is every part of the robot list and the hand list named in the assembly manual?   python tools/manual_check.py"""
import csv, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]; text = (R / 'docs/assembly_manual.md').read_text()
text += ''.join(f' {m[1]}{c}' for m in re.finditer(r'`(\w+_)a`, `_b`, `_c`', text) for c in 'bc')                     # `x_a`, `_b`, `_c` names three parts
named = lambda n: re.search(rf'(?<!\w){re.escape(n)}(?!\w)', text); missing = []
for f in ('robot', 'hand'):
    for r in list(csv.reader(open(R / f'hardware/{f}/parts_list.csv')))[1:]:
        if r and not named(r[0]) and not (r[0].startswith('hand_') and named(r[0][5:])): missing.append(f'{f}: {r[0]}')
print('missing in the manual:', ', '.join(missing) or 'none')
