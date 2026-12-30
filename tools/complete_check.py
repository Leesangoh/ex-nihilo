#!/usr/bin/env python3
"""Is anything missing that somebody would need to build the robot? Counts, and fails if one thing is missing or out of date.
What it cannot see: whether the design works. Nothing was built.      python tools/complete_check.py"""
import collections, csv, glob, os, re, subprocess, sys, zipfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(R); sys.path.insert(0, 'tools'); sys.path.insert(0, 'tools/fab')
rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8'))); BAD = []; DONE = []
def check(what, n, miss): DONE.append((what, n, len(miss))); BAD.extend(f'{what}: {m}' for m in miss)
from parts_list import parts; from publish import stamp
SETS = {'robot': ('hardware/robot/source', ['main']), 'motor_L': ('hardware/motor_L/source', ['main']), 'motor_F': ('hardware/joint_motors/source', ['f_motor']), 'motor_M': ('hardware/joint_motors/source', ['m_motor']), 'motor_S': ('hardware/joint_motors/source', ['s_motor']), 'motor_XS': ('hardware/joint_motors/source', ['x_motor']), 'motor_W': ('hardware/wrist_motor_W/source', None), 'finger_motor': ('hardware/hand_motors/source', ['finger']), 'palm_motor': ('hardware/hand_motors/source', ['palm']), 'hand': ('hardware/hand/source', ['main'])}
IDX = {r['part']: r for r in rd('hardware/parts/index.csv')}; SHOP = rd('hardware/shopping_list.csv'); shop_text = '\n'.join(' | '.join(r.values()) for r in SHOP); robot_parts = {f[:-9] for f in os.listdir('hardware/robot/source') if f.endswith('.part.txt')}
# 1 every part of every assembly
made = bought = 0; m1, m2, m3, m4, seen = [], [], [], [], set()
for s, (d, A) in SETS.items():
    A = [f'{d}/{a}.asm.txt' for a in A] if A else glob.glob(d + '/*.asm.txt'); use = set()
    for a in A:
        if not os.path.exists(a): m1.append(f'{s}: assembly {a}'); continue
        use |= set(re.findall(r'^\s*use \w+ = part\("(\w+)\.part"', open(a, encoding='utf8').read(), re.M))
    for p in sorted(use):
        if s == 'robot' and p.startswith('l_') or s == 'hand' and 'hand_' + p in robot_parts: continue                     # drawn once, in motor_L and in robot
        t = open(f'{d}/{p}.part.txt', encoding='utf8').read(); k = f'{s}/{p}'
        if re.search(r'^\s*bought', t, re.M):
            bought += 1
            if not re.search(r'^\s*designation "', t, re.M): m2.append(f'{k} has no order text')
            continue
        made += 1; V = [q for q in IDX if q == k or re.fullmatch(re.escape(k) + r'_\d+', q)]
        if not V: m1.append(k); continue
        for q in V:
            seen.add(q)
            for e in ('step', 'pdf'):
                if not os.path.exists(f'hardware/parts/{q}.{e}') or os.path.getsize(f'hardware/parts/{q}.{e}') < 900: m1.append(f'{q}.{e}')
            r = IDX[q]
            if r['fingerprint'] != stamp(d, p): m3.append(f'{q} was changed after its drawing')
            for c in ('material', 'made by', 'size mm'):
                if not r[c]: m4.append(f'{q}: no {c}')
            if int(r['pieces for the robot']) < 1: m4.append(f'{q}: no pieces')
check('parts to make: 3D file and drawing', made, m1); check('drawings that match the design', len(seen), m3); check('material, way of making, size, pieces', len(seen), m4); check('bought parts: order text', bought, m2)
mto = [q for q, r in IDX.items() if r['state'] == 'made to order']; doc = open('docs/made_to_order.md', encoding='utf8').read(); check('parts no catalogue has: specification and drawing', len(mto), [q for q in mto if f'parts/{q}.pdf' not in doc or not os.path.exists(f'hardware/parts/{q}.pdf')])
# 2 shopping list
check('shopping list: every line has a state and a product or a full description', len(SHOP), [f"line {r['no']} {r['item']}" for r in SHOP if not r['state'] or 'choose' in r['state'] or not (r['part number'].strip() or 'description' in r['state'])])
q = subprocess.run([sys.executable, 'tools/shopping_list.py'], capture_output=True, text=True); check('shopping list can be made from the design files', 1, [] if q.returncode == 0 else [(q.stdout + q.stderr)[-300:]]); check('shopping list is the newest', 1, [] if '\n'.join(' | '.join(r.values()) for r in rd('hardware/shopping_list.csv')) == shop_text else ['it was old and has been made again'])
# 3 gears
G = {(r['motor'], r['part']) for r in rd('hardware/gears/gears.csv')}; names = {p for _, p in G}; g = set()
for d, _ in SETS.values(): g |= {os.path.basename(f)[:-9] for f in glob.glob(d + '/*.part.txt') if re.search(r'[= (]gear\(\d+, module', open(f, encoding='utf8').read()) and not os.path.basename(f).startswith(('l_', 'hand_'))}
check('gears: order data', len(g), sorted(x for x in g if x not in names)); check('gears: every value filled in', len(G), [f"{r['part']}: {k}" for r in rd('hardware/gears/gears.csv') for k in ('teeth', 'module', 'face width mm', 'quality ISO 1328-1', 'material', 'over or between pins mm') if not r[k]])
J = rd('hardware/jigs/jigs.csv'); check('tools for the motors: 3D file and drawing', len(J), [f"{r['tool']}.{e}" for r in J for e in ('step', 'stl', 'pdf') if not os.path.exists(f"hardware/jigs/{r['tool']}.{e}")])
w_ = {r['motor'] for r in rd('hardware/joint_motors/winding.csv')}; check('winding tables', len(w_), [m for m in ('L', 'F', 'M', 'S', 'XS', 'W', 'finger', 'palm') if m not in w_])
# 4 boards
E = 'hardware/electronics'; B = sorted({os.path.basename(f)[:-10] for f in glob.glob(E + '/boards/*.kicad_pcb')}); m = []; n = 0
for b in B:
    for f in (f'boards/{b}.kicad_sch', f'fab/{b}/gerbers.zip', f'fab/{b}/parts.csv', f'fab/{b}/positions.csv'):
        if not os.path.exists(f'{E}/{f}'): m.append(f)
    P = rd(f'{E}/fab/{b}/parts.csv'); n += sum(int(r['quantity']) for r in P); m += [f"{b}: {r['value']} has no maker part" for r in P if not r['maker part'] and 'not fitted' not in r['note']]; pcb = open(f'{E}/boards/{b}.kicad_pcb', encoding='utf8').read(); onb = set(re.findall(r'\(property "Reference" "([^"]+)"', pcb)); m += [f'{b}: {x} is in the parts list and not on the board' for r in P for x in r['references'].split() if x not in onb]
    z = [x.lower() for x in zipfile.ZipFile(f'{E}/fab/{b}/gerbers.zip').namelist()]; m += [f'{b}: no {k} in the order files' for k in ('f_cu', 'b_cu', 'edge_cuts', '.drl', 'f_mask', 'b_mask') if not any(k in x for x in z)]
    pos = {r['Ref']: r['Val'] for r in rd(f'{E}/fab/{b}/positions.csv')}; val = {x: r['value'] for r in P for x in r['references'].split()}; m += [f'{b}: {x} is {pos[x]} in positions.csv and {v} in parts.csv' for x, v in val.items() if x in pos and pos[x] != v]
check(f'boards ({len(B)}): circuit, layout, order files, part numbers', n, m)
# 5 wires
W = rd(E + '/wiring/signals.csv'); c = list(W[0]); check('signal wires: both ends, pins, kind', len(W), [f"{r[c[0]]}: {r[c[1]]}" for r in W if not all(r[k].strip() for k in c[:4]) or not r['kind of wire']]); H = rd(E + '/wiring/harness.csv'); check('power wires: both ends, length, thickness', len(H), [r['to'] for r in H if not all(r[k] for k in ('from', 'to', 'length mm', 'AWG, two wires'))])
# 6 programs
F = ['firmware/Makefile', 'firmware/joint_drive', 'firmware/hand', 'firmware/power_box', 'firmware/power_box/battery.c', 'computer/link_socketcan.c', 'computer/brain.py', 'computer/run.py', 'computer/camera.py', 'computer/set_up.py', 'computer/test_guard.py', 'computer/start.sh', 'tools/flash.py', 'tools/lens.py', 'tools/print_markers.py', 'training/robot']
check('programs', len(F), [f for f in F if not os.path.exists(f)])
# 7 cloth
Q = rd('hardware/suit/patterns/pieces.csv'); check('suit: flat pieces', len(Q), [r['piece'] for r in Q if not os.path.exists(f"hardware/suit/patterns/{r['piece']}.dxf")] + ([] if len(Q) == 14 else ['not 14 pieces']))
# 8 manual and links
q = subprocess.run([sys.executable, 'tools/manual_check.py'], capture_output=True, text=True).stdout.strip(); check('assembly manual names every part', 1, [] if q.endswith('none') else [q]); L = []; n = 0
for f in glob.glob('*.md') + glob.glob('docs/*.md') + glob.glob('hardware/**/*.md', recursive=True):
    for u in re.findall(r'\]\((?!https?:|#|mailto:)([^)#\s]+)', open(f, encoding='utf8').read()):
        n += 1
        if not os.path.exists(os.path.join(os.path.dirname(f), u)): L.append(f'{f} -> {u}')
check('links in the texts', n, L)
w = max(len(a) for a, _, _ in DONE); [print(f"{'ok     ' if not k else 'MISSING'} {a:<{w}} {n:>6}" + (f'   {k} missing' if k else '')) for a, n, k in DONE]
if BAD: print('\n' + '\n'.join(BAD[:60])); sys.exit(1)
print('\nNothing is missing that this program can count. It does not prove that the robot works: nothing was built, and docs/limits.md lists what only makers and experts can settle.')
