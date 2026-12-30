#!/usr/bin/env python3
"""One list of everything that has to be bought or made for one robot: hardware/shopping_list.csv
Reads the parts lists of the robot, hands, motors, boards and wires, adds them up, and adds the products of hardware/products.csv.
Stops if a line of any list is not in the result.   python3 tools/shopping_list.py"""
import csv, math, os, re, sys, collections
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hardware')); rd = lambda p: list(csv.DictReader(open(p, encoding='utf-8')))
MOT = dict(L=2, F=3, M=11, S=7, XS=3, W=4, finger=22, palm=10)
OUT, SEEN, WANT = [], set(), set(); STD = [2, 2.5, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20, 22, 25, 30, 35, 40, 45, 50, 55, 60]
COL = ['no', 'group', 'item', 'maker', 'part number', 'needed', 'buy', 'unit', 'where to buy', 'order number', 'USD each', 'state', 'goes to', 'remark']


def add(group, item, maker, pn, need, buy, unit, shop, order, usd, state, to, remark=''): OUT.append([group, item, maker, pn, need, buy, unit, shop, order, usd, state, to, remark])


# electronic parts
P = {r['maker part']: r for r in rd('electronics/fab/products.csv')}; E = collections.OrderedDict()
for r in rd('electronics/fab/parts_whole_robot.csv'):
    if 'not fitted' in r['note']: continue
    e = E.setdefault(r['maker part'], dict(n=0, v=[], b=[], r=[], alt=r['second source'])); e['n'] += int(r['quantity']); e['v'].append(r['value']); e['b'] += [x.split()[0] for x in r['boards'].split(', ')]; e['r'].append(r['note'])
for k, e in sorted(E.items(), key=lambda x: -x[1]['n']):
    p = P[k]; n = e['n']; usd = p['USD each']; small = usd and float(usd) < .06; buy = max(20, math.ceil(n * 1.1) + 10) if small else math.ceil(n * 1.05) + 1; stock = int(p['stock 2026-12-21'] or 0)
    v = list(dict.fromkeys(e['v'])); note = [x for x in dict.fromkeys(e['r']) if x and 'order' not in x.lower()]; low = stock < buy
    add('A Electronic parts', v[0] if len(v) < 4 else f'{v[0]} and {len(v) - 1} more', p['maker'], k, n, buy, 'pcs', 'PROSEMI, the maker, or its dealers' if k == 'DHC45-40A' else 'Digi-Key or Mouser' if low else 'LCSC', '' if low else p['LCSC number'], usd, 'order early' if low else 'order', ' '.join(dict.fromkeys(e['b'])),
        '. '.join(note + ([f'only {stock} at LCSC on 2026-12-21'] if low and p['stock 2026-12-21'] else []) + ([f"second source {e['alt']}"] if e['alt'] else [])))
# bare boards
for r in rd('products.csv'):
    if r['group'] == 'board': add('B Bare boards', f"{r['item']}, {r['layers']} copper layers, {r['thickness']} mm", 'made to order', f"electronics/fab/{r['item']}/gerbers.zip", int(r['needed']), max(5, int(r['needed']) + 1), 'pcs', 'JLCPCB, PCBWay or another board maker', '', '', 'expert first', 'see docs/electronics.md', r['remark'])
# wires: length from the wiring lists plus 20 %
H, S, T = rd('electronics/wiring/harness.csv'), rd('electronics/wiring/signals.csv'), rd('electronics/wiring/tails.csv'); L = collections.Counter(); WANT |= {('harness', i) for i in range(len(H))} | {('signals', i) for i in range(len(S))}
for i, r in enumerate(H):
    SEEN.add(('harness', i))
    if r['branch'] != 'KEY': L['AWG ' + r['AWG, two wires']] += 2 * float(r['length mm'])         # KEY is counted in signals.csv
for i, r in enumerate(S):
    k, n = r['kind of wire'], float(r['length mm'] if r['length mm'].strip() else 0); SEEN.add(('signals', i)); c = r['cable']; m = re.match(r'(\d+) piece', r['note']); q = int(m[1]) if m else 32 if c == 'INSIDE A HAND' else 1
    if c in ('HAND 18 V', 'BRAKE'): continue                                                       # in harness.csv
    if k.startswith('4 x 0.14'): L['CAN'] += n
    elif 'twisted pairs AWG 26' in k: L['AWG 26'] += 8 * n
    elif 'four wires AWG 26' in k: L['AWG 26'] += 4 * n
    elif k.startswith('five wires AWG 28'): L['IMU'] += n
    elif k.startswith('AWG 28'): L['AWG 28'] += 16 * n
    elif k.startswith('AWG 30'): L['AWG 30'] += q * n * (4 if 'winding' in r['to'] else 6)
    elif k.startswith('AWG 24'): L['AWG 24'] += q * n * 3
    elif 'ribbon' in k: L['ribbon'] += n
    elif 'USB 3' in k: L['USB'] += 2
    elif k.startswith('AWG'): L[' '.join(k.split()[:2]).rstrip(',')] += n * (1 if c == 'KEY' else 2)
    elif k in ('part of the film', 'wires of the fan', 'wires of the winding'): pass
    else: sys.exit('wire not understood: ' + k)
sp = collections.Counter(); tail = collections.Counter()
for r in T: sp[r['crimp splice'].split()[-1]] += int(r['splices']); tail[r['tail wire'].split()[-1]] += 2 * 120; L['AWG 30'] += 4 * 80
VAR = {'len:' + k: v / 1000 for k, v in L.items()} | {'splice:' + k: v for k, v in sp.items()} | {'tail:' + k: v / 1000 for k, v in tail.items()} | {'mot:' + k: v for k, v in MOT.items()}
W = {r['motor']: r for r in rd('joint_motors/magnet_wire.csv')}
for d in {r['bare_diameter_mm'] for r in W.values()}: VAR['cu:' + d] = sum(float(r['copper_per_motor_g']) * MOT[k] for k, r in W.items() if r['bare_diameter_mm'] == d) / 1000
used = set()


def value(s):
    """'7', 'len:AWG 12*1.2', 'mot:F*4+mot:M*4'"""
    t = 0
    for a in s.split('+'):
        f = 1.
        for b in a.split('*'):
            b = b.strip(); f *= VAR[b] if b in VAR else float(b); used.add(b)
        t += f
    return t


# wires, plugs, devices, supplies and tools: chosen by hand
for r in rd('products.csv'):
    if r['group'] == 'board': continue
    n = value(r['needed']); unit = r['unit']; buy = value(r['buy']) if r['buy'] else n; n = round(n, 2) if unit in ('m', 'kg') else math.ceil(n - 1e-9); buy = math.ceil(buy - 1e-9) if unit != 'kg' else math.ceil(buy * 10) / 10
    add(r['group'], r['item'], r['maker'], r['part number'], n, buy, unit, r['where to buy'], r['order number'], r['USD each'], r['state'], r['goes to'], r['remark'])
for k in VAR:
    if k.split(':')[0] in ('len', 'splice', 'tail', 'cu') and k not in used: sys.exit(f'{k} {VAR[k]} is in the lists but not in products.csv')
# screws, pins and other bought parts of robot, hands and motors
R = []
for r in rd('robot/parts_list.csv'): R.append(('robot', r['part'], r['name'], int(r['pieces']), r['made'] == 'bought', r['bought_part'], r['material'], r['made'], r.get('or_made', '')))
inrobot = {r[1] for r in R}
for r in rd('hand/parts_list.csv'):
    if 'hand_' + r['part'] not in inrobot: R.append(('hands', r['part'], r['name'], 2 * int(r['pieces']), r['made'] == 'bought', r['bought_part'], r['material'], r['made'], r.get('or_made', '')))
for k, p in dict(L='motor_L/parts_list.csv', F='joint_motors/parts_list_F.csv', M='joint_motors/parts_list_M.csv', S='joint_motors/parts_list_S.csv', XS='joint_motors/parts_list_XS.csv', W='wrist_motor_W/parts_list.csv').items():
    for r in rd(p):
        if r['id'] not in ('total', 'stops_240deg'): R.append(('motor ' + k, r['id'], re.sub(r'^(F|M|S|XS|W) ', '', r['name']), MOT[k] * int(r['count'] or 1), r['kind'] == 'buy', r['size or process'], r['material'], r['size or process'], ''))
for r in rd('hand_motors/parts_list.csv'):
    k = r['motor'].split()[0]; n = MOT.get(k, 1); R.append((r['motor'], r['id'], r['name'], n * int(r['count'] or 1), r['kind'] == 'buy', r['size or process'], r['material'], r['size or process'], ''))
SKIP = {r['skip']: r['why'] for r in rd('products_covered.csv')}; FA = collections.OrderedDict(); OTHER = collections.OrderedDict(); MADE = []


def fasteners(t, pieces):
    """[(kind, d, length, grade, number)] or None"""
    o = []; std = None; t = t.replace(' type low head', '').replace(', thread lock', '').replace(' with lock nut', '')
    for s in re.split(r' \+ |\. |, with ', t):
        s = s.strip().rstrip('.'); m = re.search(r'(ISO|DIN) (\d+)', s); std = m[0] if m and m[0] != 'ISO 8734' else std; pin = bool(re.match(r'pin |\d+ dowel', s)) or 'ISO 8734' in s; q = re.search(r', (\d+) pcs?', s) or re.search(r'^(\d+) dowel', s)
        z = re.search(r'M(\d+\.?\d*) ?x ?(\d+\.?\d*)', s) or (pin and re.search(r'(?:ISO 8734 |pin )(\d+\.?\d*) ?x ?(\d+\.?\d*)', s))
        if not z or not pin and std is None: return None
        g = re.search(r'\b(8\.8|10\.9|12\.9)\b', s); o.append((('ISO 8734' if pin else std) + (' low head' if 'low head' in s else ''), float(z[1]), float(z[2]), g[1] if g else '', int(q[1]) if q else 1))
    return o


for src, i, name, n, bought, t, mat, how, alt in R:
    key = (src, i); WANT.add(key)
    if f'{src}/{i}' in SKIP or f'*/{i}' in SKIP: SEEN.add(key); continue
    if not bought: MADE.append((src, i, name, n, mat, how, alt)); SEEN.add(key); continue
    f = fasteners(t, n) if re.search(r'ISO (4762|10642|7380|14580|8734|4035)|DIN (912|913)', t) and 'bored' not in t and 'DLC' not in t else None
    if f:
        for s, d, l, g, q in f: e = FA.setdefault((s, d, l, g), [0, []]); e[0] += q * n; e[1].append(f'{src} {i}')
    else: e = OTHER.setdefault((t or name, mat), [0, [], name]); e[0] += n; e[1].append(f'{src} {i}')
    SEEN.add(key)
fmt = lambda x: f'{x:g}'
for (s, d, l, g), (n, w) in sorted(FA.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
    pin = s.startswith('ISO 8734'); up = min((x for x in STD if x >= l - 1e-9), default=l); cut = '' if up == l else f'cut to {fmt(l)} mm'; std_d = d in (1, 1.4, 1.5, 1.6, 2, 2.5, 3, 4, 5, 6, 8, 10)
    kind = 'dowel pin' if pin else {'ISO 10642': 'countersunk screw', 'ISO 4762': 'socket head screw', 'ISO 7380': 'button head screw', 'ISO 14580': 'low head screw', 'DIN 913': 'set screw', 'ISO 4035': 'thin nut'}.get(s.split(' low')[0], 'screw')
    name = f"{'' if pin else 'M'}{fmt(d)} x {fmt(up)}{' ' + g if g else ''}"; miss = f'{s} {name}'; dest = collections.Counter(x.split(' ')[0] if not x.startswith('motor') and ' motor' not in x else ' '.join(x.split(' ')[:2]) for x in w)
    add('E Screws and pins', f'{kind} {name}', 'any, to the standard', miss, n, math.ceil(n * 1.1) + 5, 'pcs', 'Misumi, Accu, Bossard', '', '', 'order, then shorten' if cut else 'order', ', '.join(dict.fromkeys(' '.join(x.split(' ')[-1:]) for x in w)) if len(w) < 7 else ', '.join(dest), cut)
X = {r['text']: r for r in rd('products_named.csv')}; no = []
for (t, mat), (n, w, name) in OTHER.items():
    x = next((x for k, x in X.items() if t.startswith(k)), None)
    if not x: no.append(t); continue
    x['hit'] = 1; per = int(x['pieces per line'] or 1); add('F Bearings, magnets and other bought parts', x['item'] or name, x['maker'], x['part number'] or t, n * per, math.ceil(n * per * float(x['spare'] or 1)), x['unit'] or 'pcs', x['where to buy'], x['order number'], x['USD each'], x['state'], ', '.join(dict.fromkeys(w)) if len(w) < 6 else f'{w[0]} and {len(w) - 1} more places', x['remark'])
if no: print('\n'.join(['NO PRODUCT FOR:'] + no)); sys.exit(1)
for k, x in X.items():
    if 'hit' not in x: sys.exit('unused line in products_named.csv: ' + k)
# parts to be made
for src, i, name, n, mat, how, alt in sorted(MADE, key=lambda x: (x[0] != 'robot', x[0] != 'hands', x[0])):
    how = how.split('. Winding order')[0]; add('I Parts to be made', name, 'made to order', f'{src}: {i}', n, n, 'pcs', 'machine shop, printing or moulding service', '', '', 'make', src, f"{mat}. {how}" + (f'. Or: {alt}' if alt else ''))
miss = WANT - SEEN
if miss: sys.exit(f'not in the shopping list: {miss}')
OUT.sort(key=lambda r: r[0])
with open('shopping_list.csv', 'w', newline='', encoding='utf-8') as h: w = csv.writer(h, lineterminator='\n'); w.writerow(COL); w.writerows([[i + 1] + [str(c).replace('°C', 'C').replace(' °', ' deg').replace('×', 'x') for c in r] for i, r in enumerate(OUT)])
c = collections.Counter(r[0] for r in OUT); s = collections.Counter(r[10] for r in OUT); print(len(OUT), 'lines'); [print(f'  {n:4d}  {k}') for k, n in sorted(c.items())]; print(dict(s)); print(len(WANT), 'lines of the other lists are all covered')
