"""Finds for every hole and round face of a part what sits in it, and gives it a thread, a clearance or an ISO fit.
Input: one STEP per part (step/<set>/<part>.step), the built assemblies (asm/<set>.json of 3D Builds) and jobs.json (which part belongs to which place). Output: fits.csv and features.json.
The fits are a first proposal by rule, by the kind of the mating part. An engineer has to confirm them.    python mates.py WORKDIR"""
import collections, csv, json, os, re, sys
import numpy as np
from scipy.spatial import cKDTree
from iso286 import lim
from step_features import feats
TAP = {1.4: 1.1, 1.6: 1.25, 2: 1.6, 2.5: 2.05, 3: 2.5, 4: 3.3, 5: 4.2, 6: 5., 8: 6.8, 10: 8.5}; PITCH = {1.4: .3, 1.6: .35, 2: .4, 2.5: .45, 3: .5, 4: .7, 5: .8, 6: 1., 8: 1.25, 10: 1.5}
HARD = re.compile('steel|Ti-6|iron|stainless', re.I)
def kind(name, text):
    t = (name + ' ' + text).lower()
    for k, p in (('screw', r'iso (4762|10642|7380|14580)|din (912|913|580)|screw|grub'), ('pin', r'iso 8734|dowel'), ('roller', 'crossed roller'), ('cup', r'\bhk\d'), ('cage', r'\bk\d+x'), ('needle', r'\bna\d'), ('bush', r'bush|du\b'), ('ball', 'spherical bearing ball'), ('snap', 'retaining ring'),
                 ('bearing', r'ball bearing|\b6[78]\d\d\b|\bmr\d|thrust bearing|rotor bearing|output bearing'), ('magnet', 'magnet'), ('motor', 'actuator|joint motor|screw motor')):
        if re.search(p, t): return k
    return 'part'
def rule(inner, k, mat, mk, mname, name, d):
    """fit of this face. inner: a hole of the part. k: what sits there"""
    if k == 'pin': return ('H7' if inner else 'm6'), 'pin ISO 8734 m6'
    if k == 'roller': return ('H7' if inner else 'h5'), 'crossed roller bearing'
    if k == 'bearing': return ('H6' if inner else 'js5'), 'ball bearing, with retaining compound'
    if k == 'cup': return (('N6' if HARD.search(mat) else 'R6') if inner else 'h5'), 'drawn cup needle bearing'
    if k == 'needle': return (('K6' if HARD.search(mat) else 'M6') if inner else 'k5'), 'needle bearing'
    if k == 'cage': return ('G6' if inner else 'h5'), 'needle cage, hardened 58 HRC and ground'
    if k == 'bush': return ('H7' if inner else 'f7'), 'dry bush'
    if k == 'ball': return ('H7' if inner else 'g6'), 'ball of the rod end'
    if k == 'magnet': return ('H9' if inner else 'e8'), 'magnet, glued'
    if k == 'motor': return ('H7' if inner else 'g6'), 'centring of the motor'
    if k == 'snap': return ('H11' if inner else 'h11'), 'groove of the retaining ring'
    n = (name + ' ' + mname).lower()
    if 'stator' in n: own = 'stator' in name.lower(); return ('H7' if inner else 'n6'), 'stator core warmed to 120 C, housing cold' if own == inner else 'stator core, housing warmed to 100 C'
    if 'ring gear' in n: return ('H7' if inner else 'h6'), 'ring gear, with retaining compound'
    if mk == 'soft': return ('H9' if inner else 'h9'), 'plastic or rubber part'
    return ('H7' if inner else 'g6'), 'centring'
SOFT = re.compile('TPU|polyurethane|PA12|PC-ABS|PA66|rubber|Polycarbonate|silicone|PEEK|POM|epoxy|FR4|FR-4', re.I)
def load(W):
    J = json.load(open(W + '/jobs.json')); P = {}
    for s, p, n, arg, ids in J:
        f = f'{W}/step/{s}/{n}.step'
        if os.path.exists(f): P[s, n] = dict(set=s, file=p, name=n, ids=ids, path=f)
    return P
SRC = {'robot': 'robot/source', 'motor_L': 'motor_L/source', 'motor_W': 'wrist_motor_W/source', 'hand': 'hand/source', 'finger_motor': 'hand_motors/source', 'palm_motor': 'hand_motors/source'}
def info(H, s, p):
    t = open(f"{H}/{SRC.get(s, 'joint_motors/source')}/{p}.part.txt", encoding='utf8').read(); g = lambda r: (re.search(r, t, re.M) or [None, ''])[1]
    import orders
    b = bool(re.search(r'^\s*bought', t, re.M)); d_ = g(r'^\s*designation "([^"]*)"'); sp = orders.spec(d_) if b else None; row = max((r for r in orders.ROWS if r['text'] and r['text'] in d_), key=lambda r: len(r['text']), default=None)
    return dict(spec=sp, each=int(float(row['pieces per line'])) if row and sp else 1, src=t, title=g(r'^part "([^"]*)"'), material=g(r'^\s*material "([^"]*)"'), bought=bool(re.search(r'^\s*bought', t, re.M)), made=g(r'^\s*made by ([^\n]*)'), other=g(r'^\s*or made by ([^\n]*)'), des=g(r'^\s*designation "([^"]*)"'), rho=g(r'^\s*material "[^"]*" \([^)\n]*density: ([\d.]+)'), mass=g(r'^\s*mass ([^\n]*)'), gear='gear(' in t, text=t)
# dowel holes of the motors that meet their pins only in the robot: (part, diameter, length)
DOWEL = {('carrier2', 5., 7.), ('f_carrier2', 4., 7.4), ('m_front', 3., 5.), ('m_carrier2', 3., 4.), ('s_front', 2.5, 5.), ('s_carrier2', 2., 4.), ('x_front', 2., 5.)}
CAGE = {'planet1', 'planet2', 'f_planet2', 'm_planet2'}                      # planets that run on needle cages: the bore is the outer race
def alone(part, x, src):
    """holes without a partner in the same assembly: dowel holes, threads and clearance holes named by the source file"""
    d, l = 2 * x['r'], x['b'] - x['a']
    if part in CAGE and d > 9: return 'G6', 'outer race of the needle cage, hardened 58 HRC and ground'
    if any(p == part and abs(d - D) < .02 and abs(l - L) < .3 for p, D, L in DOWEL): return 'H7', 'pin ISO 8734 m6, reamed together with the mating part'
    if part.startswith(('hand_', 'mid_', 'tip_', 'thumb_', 'end_')) and min(abs(d - 3.), abs(d - 2.), abs(d - 5.), abs(d - 1.5)) < .01 and l > 1.3: return 'H7', 'hinge or finger pin, reamed'
    for z in re.findall(r'thread: "M(\d+\.?\d*)"', src):
        if abs(d - TAP[float(z)]) < .02: return f'M{z}', f'thread M{z} x {PITCH[float(z)]:g} - 6H'
    if re.match(r'(f_|m_|s_|x_)?(front|housing|carrier2|body)|[fp]_body|w_', part) and l > 2.4:
        for z, t in TAP.items():
            if abs(d - t) < .02: return f'M{z:g}', f'thread M{z:g} x {PITCH[z]:g} - 6H'
    for z in TAP:
        if z * 1.04 < d <= z * 1.15 + .11 and d - z >= .15 and l > 1: return 'H13', f'clearance for M{z:g}'
    return '', ''
def run(W, H, say=print):
    P = load(W); I = {k: info(H, k[0], v['file']) for k, v in P.items()}; out = {}; rows = []
    for s in sorted({k[0] for k in P}):
        f = f'{W}/asm/{s}.json'
        if not os.path.exists(f): say('no assembly', s); continue
        where = {i: k for k, v in P.items() if k[0] == s for i in v['ids']}; X = []; meta = []; first = {}; count = collections.Counter(); mir = collections.Counter()
        for b in json.load(open(f))['bodies']:
            i = b['id'].split('#')[-1]; k = where.get(i.split('[')[0])
            if k is None: continue
            M = np.array(b['matrix'], float).reshape(4, 4).T; count[k] += 1; mir[k] += np.linalg.det(M[:3, :3]) < 0; first.setdefault(k, i)
            for n, c in enumerate(feats(P[k]['path'])['cyl']):
                d = M[:3, :3] @ np.array(c['d']); o = M[:3, :3] @ np.array(c['o']) + M[:3, 3]; u = 1 if d[np.argmax(abs(d))] > 0 else -1; q = o - (o @ d) * d; a, e = sorted((u * (o @ d + c['a']), u * (o @ d + c['b']))); X.append([*(u * d * 150), *q]); meta.append((k, i, n, a, e, c['r'], c['inner'], c['turn']))
        T = cKDTree(np.array(X)) if X else None; by = collections.defaultdict(list)
        for j, m in enumerate(meta): by[m[1]].append(j)
        for k, i in first.items():
            if I[k]['bought'] and not I[k]['spec']: continue
            F = []
            for j in by[i]:
                _, _, n, a, e, r, inner, turn = meta[j]; c = feats(P[k]['path'])['cyl'][n]; best = None
                for q in T.query_ball_point(X[j], .3):
                    k2, i2, n2, a2, e2, r2, in2, t2 = meta[q]
                    if i2 == i or in2 == inner or abs(r2 - r) > max(.6, .06 * r) or min(e, e2) - max(a, a2) < .3 or t2 < .15: continue
                    kk = kind(I[k2]['title'], I[k2]['des'] if I[k2]['bought'] else ''); gap = (r - r2) if inner else (r2 - r); w = (abs(gap) > .03 and kk != 'screw', kk == 'part', r2 > r + 1e-6 and kk != 'screw', abs(gap), -(min(e, e2) - max(a, a2)))
                    if best is None or w < best[0]: best = (w, k2, kk, gap, r2)
                x = dict(n=n, o=c['o'], d=c['d'], a=c['a'], b=c['b'], r=r, inner=inner, turn=turn, fit='', note='', mate='')
                if best:
                    _, k2, kk, gap, r2 = best; x['mate'] = I[k2]['title']; mat = I[k]['material']; D = 2 * r
                    pins = [float(q) for q in re.findall(r'ISO 8734 (\d+\.?\d*) ?x', I[k2]['des'])]
                    if inner and any(abs(D - q) < .06 for q in pins): x['fit'], x['note'] = 'H7', 'pin ISO 8734 m6, reamed together with the mating part'
                    elif kk == 'screw' and inner:
                        z = min(TAP, key=lambda z: abs(2 * r2 - z)); named = [float(q) for q in re.findall(r'M(\d+\.?\d*) ?x', I[k2]['des'])]
                        if named and min(abs(2 * r2 - q) for q in named) > .16: x['fit'] = 'H13'; x['note'] = 'room for the head of ' + ' or '.join(f'M{q:g}' for q in sorted(set(named)))
                        elif gap < -.06: x['fit'] = f'M{z:g}'; x['note'] = f'thread M{z:g} x {PITCH[z]:g} - 6H'
                        else: x['fit'] = 'H13'; x['note'] = f'clearance for M{z:g}'
                    elif abs(gap) <= .031 and turn > .3 and kk != 'screw' and 1 <= D <= 180:
                        x['fit'], x['note'] = rule(inner, kk, mat, 'soft' if SOFT.search(I[k2]['material']) or SOFT.search(mat) else '', I[k2]['title'], I[k]['title'], D)
                    elif kk != 'screw' and turn > .6: x['note'] = f'clear of {I[k2]["title"]} by {gap:.2f}'
                if inner and not x['fit'] and turn > .9 and r < 8: x['fit'], x['note'] = alone(k[1], x, I[k]['src'])
                if I[k]['spec'] and I[k]['spec'][3] == 'planet pins' and not inner and turn > .9: x['fit'], x['note'] = 'h5', 'runs in a needle cage or a bush'
                if I[k]['spec'] and I[k]['spec'][3].startswith('balls') and inner: x['note'] = 'pin of the joint'
                if turn > .6 or x['fit']: F.append(x)
            out['/'.join(k)] = dict(features=F, pieces=count[k] - mir[k], mirrored=mir[k])
            for x in F:
                if x['fit'] and not x['note'].startswith('thread') and x['fit'] != 'H13': lo, hi = lim(2 * x['r'], x['fit']); rows.append([*k, 'hole' if x['inner'] else 'shaft', f"{2 * x['r']:.3f}", f"{x['b'] - x['a']:.2f}", x['fit'], f'{lo:+g}', f'{hi:+g}', x['mate'], x['note']])
        say(s, len(first), 'different parts,', len(meta), 'round faces')
    return P, I, out, rows
if __name__ == '__main__':
    W = sys.argv[1]; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hardware'); P, I, out, rows = run(W, H); json.dump(out, open(W + '/features.json', 'w'), default=float); U = collections.Counter(map(tuple, rows))
    w = csv.writer(open(W + '/fits.csv', 'w', newline=''), lineterminator='\n'); w.writerow(['set', 'part', 'face', 'diameter mm', 'length mm', 'fit', 'lower um', 'upper um', 'mating part', 'reason', 'places']); w.writerows([*r, n] for r, n in U.items()); print(len(U), 'fits'); print(collections.Counter(r[5] for r in rows))
