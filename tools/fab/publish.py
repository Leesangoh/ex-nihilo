"""Puts one 3D file and one drawing for every part that has to be made into hardware/parts, with a list: hardware/parts/index.csv.
Run after exp.py, mates.py and draw.py.    python publish.py WORKDIR"""
import csv, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(HERE, '../../hardware')
PER = {'motor_L': 2, 'motor_F': 3, 'motor_M': 11, 'motor_S': 7, 'motor_XS': 3, 'motor_W': 4, 'finger_motor': 22, 'palm_motor': 10, 'robot': 1, 'hand': 2}


def stamp(folder, part, got=None):
    """fingerprint of a part file and of all part files it uses. complete_check.py compares it, so that an old drawing is noticed"""
    got = {} if got is None else got
    if part in got: return ''
    t = open(f'{folder}/{part}.part.txt', encoding='utf8').read(); got[part] = hashlib.sha1(t.encode()).hexdigest(); [stamp(folder, q, got) for q in re.findall(r'"(\w+)\.part"', t)]
    return hashlib.sha1(''.join(got[k] for k in sorted(got)).encode()).hexdigest()[:12]


if __name__ == '__main__':
    import mates
    from step_features import feats
    W = sys.argv[1]; P = mates.load(W); FE = json.load(open(W + '/features.json')); O = H + '/parts'; os.makedirs(O, exist_ok=True); rows = []; keep = set(); J = {(s, n): (p, arg) for s, p, n, arg, ids in json.load(open(W + '/jobs.json'))}
    for k in sorted(FE):
        s, n = k.split('/')
        if s == 'robot' and n.startswith('l_'): continue                             # the knee motor, drawn in the set motor_L
        I = mates.info(H, s, P[s, n]['file']); D = FE[k]; f = feats(P[s, n]['path']); os.makedirs(f'{O}/{s}', exist_ok=True)
        for e, src in (('step', P[s, n]['path']), ('pdf', f'{W}/pdf/{k}.pdf')): shutil.copy(src, f'{O}/{k}.{e}'); keep.add(f'{s}/{n}.{e}')
        rho = re.search(r'density: ([\d.]+)', re.search(r'^\s*material .*', I['src'], re.M)[0]); q = int(D['pieces'] + D['mirrored']) * I['each']; b = f['box']
        rows.append({'part': k, 'name': I['title'], 'state': 'made to order' if I['spec'] else 'make', 'pieces in one ' + 'assembly': q, 'mirrored of these': int(D['mirrored']), 'pieces for the robot': q * PER[s], 'material': I['material'], 'made by': re.sub('"', '', I['made']) or 'the maker', 'or made by': re.sub('"', '', I['other']), 'heat or finish': '', 'size mm': ' x '.join(f'{b[i + 3] - b[i]:.1f}' for i in range(3)), 'volume mm3': round(f['volume']), 'faces with a fit': sum(1 for x in D['features'] if x['fit'] and x['fit'] != 'H13' and not x['note'].startswith('thread')), 'threads': sum(1 for x in D['features'] if x['note'].startswith('thread')), 'variant': J[s, n][1].strip(', '), 'source': f"{mates.SRC.get(s, 'joint_motors/source')}/{P[s, n]['file']}.part.txt", 'fingerprint': stamp(f"{H}/{mates.SRC.get(s, 'joint_motors/source')}", P[s, n]['file'])})
        rows[-1].pop('heat or finish')
    for r, _, F in os.walk(O): [os.remove(os.path.join(r, x)) for x in F if x.endswith(('.step', '.pdf')) and os.path.relpath(os.path.join(r, x), O) not in keep]
    w = csv.DictWriter(open(O + '/index.csv', 'w', newline='', encoding='utf8'), rows[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(rows); shutil.copy(W + '/fits.csv', O + '/fits.csv'); print(len(rows), 'parts,', sum(r['pieces for the robot'] for r in rows), 'pieces')
