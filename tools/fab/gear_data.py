"""Order data for every gear of the robot, read from the part files: size, tooth numbers, profile shift, sizes to measure, quality, lead relief.
    python gear_data.py            -> hardware/gears/gears.csv"""
import csv, json, math, os, re
import numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hardware') + '/'; A = math.radians(20); inv = lambda a: math.tan(a) - a
R = json.load(open(H + 'joint_motors/gear_teeth.json')); SET = [('L', 'motor_L/source/', ''), ('F', 'joint_motors/source/', 'f_'), ('M', 'joint_motors/source/', 'm_'), ('S', 'joint_motors/source/', 's_'), ('XS', 'joint_motors/source/', 'x_'), ('finger', 'hand_motors/source/', 'f_'), ('palm', 'hand_motors/source/', 'p_')]
PIECES = dict(L=2, F=3, M=11, S=7, XS=3, finger=22, palm=10); NP = {('L', 1): 3, ('L', 2): 4, ('F', 1): 4, ('F', 2): 5, ('M', 1): 4, ('M', 2): 4, ('S', 1): 4, ('S', 2): 3, ('XS', 1): 4, ('XS', 2): 3}
def solve(f, a, b):
    for _ in range(80): c = (a + b) / 2; a, b = (c, b) if f(a) * f(c) > 0 else (a, c)
    return (a + b) / 2
def span(z, m, x, thin):
    """teeth to span and length over them, after the thinning of the tooth on the pitch circle"""
    k = max(2, round(z * math.acos(z * math.cos(A) / (z + 2 * x)) / math.pi + .5) if z + 2 * x > z * math.cos(A) else 2); return k, m * math.cos(A) * (math.pi * (k - .5) + z * inv(A)) + 2 * x * m * math.sin(A) - thin * math.cos(A)
def pins(z, m, x, thin, inside):
    """ball or pin and the size over (outside gear) or between (ring gear)"""
    d = min((.35, .4, .45, .5, .6, .7, .8, .9, 1., 1.2, 1.4, 1.5, 1.6, 1.75, 1.8, 2.), key=lambda q: abs(q - 1.68 * m * (1 if not inside else .97))); s = m * (math.pi / 2 + 2 * x * math.tan(A)) - thin; db = z * m * math.cos(A)
    if inside: e = math.pi * m - s if False else m * (math.pi / 2 + 2 * x * math.tan(A)) + thin; v = e / (z * m) + inv(A) - d / db; a = solve(lambda q: inv(q) - v, .02, 1.2); M = db / math.cos(a); M = (M if z % 2 == 0 else M * math.cos(math.pi / 2 / z)) - d
    else: v = s / (z * m) + inv(A) + d / db - math.pi / z; a = solve(lambda q: inv(q) - v, .02, 1.2); M = db / math.cos(a); M = (M if z % 2 == 0 else M * math.cos(math.pi / 2 / z)) + d
    return d, M
rows = []
for mo, d, pre in SET:
    for part, st in (('rotor', 1), ('planet1', 1), ('ring1', 1), ('carrier1', 2), ('planet2', 2), ('ring2', 2), ('ring', 0), ('body', 0)):
        p = H + d + pre + part + '.part.txt'
        if not os.path.exists(p): continue
        t = open(p, encoding='utf8').read(); g = re.search(r'gear\((\d+), module: ([\d.]+)([^)]*)\)', t); small = mo in ('finger', 'palm')
        if g: z, m, more = int(g[1]), float(g[2]), g[3]; x = float((re.search(r'shift: ([-\d.]+)', more) or [0, 0])[1]); thin = float((re.search(r'backlash: ([\d.]+)', more) or [0, 0])[1]); inside = 'inside: true' in more
        elif small and part in ('rotor', 'carrier1'): z, m, x, thin, inside = 9, .2 if mo == 'finger' else .25, .42, 0., False
        else: continue
        q = re.search(r'(?:sun|gear_body|gear_ring|ring|teeth\w*) = (?:extrude|cut)\((?:sun_plan|gear_plan|ring_plan), (?:depth: )?([\d.]+)', t); b = float(q[1]) if q else None; q = re.search(r'param face_w(?:: \w+)? = ([\d.]+)', t); b = b or (float(q[1]) if q else None)
        stage = f'{st}' if st else '1 and 2'; rel = R.get(f'{mo} stage {st}', {}).get('ground', {}).get('um_off_at_the_driven_end') if part in ('rotor', 'carrier1') else None
        if small and part == 'carrier1': rel = float((re.search(r'relief of ([\d.]+) um', t) or [0, 0])[1]) or None
        k, W = span(z, m, x, thin) if not inside else (None, None); dp, M = pins(z, m, x, thin, inside); tol = .015 if m >= .5 else .01; n = PIECES[mo] * (1 if part in ('rotor', 'carrier1', 'ring', 'ring1', 'ring2', 'body') else NP.get((mo, st), 3))
        rows.append(dict(motor=mo, part=pre + part, stage=stage, what='ring gear' if inside else 'planet' if 'planet' in part else 'sun', pieces=n, teeth=z, module=m, **{'pressure angle deg': 20, 'helix deg': 0, 'profile shift x': x, 'face width mm': b, 'pitch circle mm': round(z * m, 4), 'base circle mm': round(z * m * math.cos(A), 4), 'tip circle mm': round(z * m + (2 * x + (-2 if inside else 2)) * m, 3) if not small else 'by the 3D file', 'root circle mm': round(z * m + (2 * x + (2.5 if inside else -2.5)) * m, 3) if not small else 'by the 3D file',
            'tooth thinned by mm': thin, 'span over teeth': k or '', 'span mm': f'{W:.3f} 0/-{tol}' if W else '', 'pin mm': dp, 'over or between pins mm': f'{M:.3f} ' + (f'+{2.5 * tol:.3f}/0' if inside else f'0/-{2.5 * tol:.3f}'), 'quality ISO 1328-1': 5 if m >= .5 else 6 if not small else 7, 'lead relief at the driven end um': rel or '', 'material': re.search(r'material "([^"]*)"', t)[1], 'flank': '58 to 62 HRC, ground Ra 0.4'}))
for part, z, x, dl in (('thumb_gear', 31, -.25, 62.7), ('thumb_pinion', 16, .25, 27.3)):
    rows.append(dict(motor='hand', part=part, stage='', what='bevel gear, straight teeth, pair 16/31, axes at 90 deg', pieces=2, teeth=z, module=.8, **{'pressure angle deg': 20, 'helix deg': 0, 'profile shift x': x, 'face width mm': 4.4, 'pitch circle mm': z * .8, 'base circle mm': '', 'tip circle mm': 'by the 3D file', 'root circle mm': 'by the 3D file', 'tooth thinned by mm': .1, 'span over teeth': '', 'span mm': '', 'pin mm': '', 'over or between pins mm': 'measured with the mating gear: backlash 0.05 to 0.10 at the mounting distance', 'quality ISO 1328-1': 7, 'lead relief at the driven end um': '', 'material': '17-4PH stainless', 'flank': f'40 to 44 HRC. Pitch cone {dl} deg, module 0.8 at the outer end'}))
if __name__ == '__main__':
    # checks: known values, and that sun + planet and ring - planet have the same centre distance
    k, w = span(24, 1., 0., 0.); assert k == 3 and abs(w - 7.7165) < 1e-3, (k, w); d, M = pins(24, 1., 0., 0., False); print('24 teeth, module 1: over', d, 'pins', round(M, 4))
    for mo in PIECES:
        G = [r for r in rows if r['motor'] == mo]
        for st in (1, 2):
            s, p = [next(r for r in G if r['what'] == w and r['stage'] == str(st)) for w in ('sun', 'planet')]; r = next(r for r in G if r['what'] == 'ring gear' and str(st) in r['stage']); a1 = (s['teeth'] + p['teeth']) * s['module'] / 2; a2 = (r['teeth'] - p['teeth']) * s['module'] / 2; n = NP.get((mo, st), 3)
            print(mo, st, 'centre', a1, a2, 'teeth', s['teeth'], p['teeth'], r['teeth'], 'evenly spaced' if (s['teeth'] + r['teeth']) % n == 0 else f'NOT even for {n}', 'shift sum', s['profile shift x'] + p['profile shift x'], r['profile shift x'] - p['profile shift x'])
    os.makedirs(H + 'gears', exist_ok=True); w = csv.DictWriter(open(H + 'gears/gears.csv', 'w', newline='', encoding='utf8'), rows[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(rows); print(len(rows), 'gears,', sum(r['pieces'] for r in rows), 'pieces')
