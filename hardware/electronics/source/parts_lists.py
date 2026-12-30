"""Parts list of every board and of the whole robot, read from the finished schematics. Part numbers: part_numbers.py. LCSC number, maker, price and stock: fab/products.csv.
Run from hardware/electronics after part_numbers.py: python3 source/parts_lists.py"""
import re, csv, glob, os, collections
from part_numbers import pick
QTY = dict(drive_L=2, drive_F=3, drive_M=11, drive_S=7, drive_XS=3, drive_W=4, hand_drive=2, power_switch=1, power_supply=1, sense_out_F=3, sense_out_M=11, sense_out_S=12, sense_finger=22,
           sense_palm=10, sense_palm_angle=10, sense_wrist_motor=4, sense_wrist_rods=2, battery_tap=1, battery_contacts=4)
H = ['quantity', 'value', 'maker part', 'second source', 'LCSC number', 'footprint', 'note', 'references']


def board(path):
    """parts of one schematic, grouped: {(value, maker part, second source, footprint, note): [references]}"""
    G = collections.OrderedDict()
    for l in open(path):
        if not l.lstrip().startswith('(symbol (lib_id'): continue
        g = lambda k: (re.search(r'\(property "%s" "([^"]*)"' % k, l) or [0, ''])[1]
        ref, v, m, fp, nt, dn = g('Reference'), g('Value'), g('MPN'), g('Footprint'), g('Note'), '(dnp yes)' in l
        if ref[0] == '#' or fp.startswith('exn:') and 'FUSE' not in fp and 'MPS' not in fp or 'TestPoint' in fp or 'NetTie' in fp or not fp: continue
        t = pick(v, fp.split(':')[-1])[1] if 'no plug fitted' not in m else None
        if v == 'MA600A': t = ('MA600AGQE-0000-Z', '', '')
        note = ', '.join(y for y in ('not fitted' if dn else '', t[2] if t else m, nt) if y)
        G.setdefault((v, t[0] if t else '', t[1] if t else '', fp.split(':')[-1], note), []).append(ref)
    return G


if __name__ == '__main__':
    P = {r['maker part']: r for r in csv.DictReader(open('fab/products.csv'))} if os.path.exists('fab/products.csv') else {}; tot = {}
    for b, q in QTY.items():
        G = board(f'boards/{b}.kicad_sch'); os.makedirs('fab/' + b, exist_ok=True)
        with open(f'fab/{b}/parts.csv', 'w', newline='') as h:
            w = csv.writer(h); w.writerow(H)
            for (v, m, a, fp, n), r in G.items(): w.writerow([len(r), v, m, a, P.get(m, {}).get('LCSC number', ''), fp, n, ' '.join(r)])
        for k, r in G.items(): z = tot.setdefault(k, [0, []]); z[0] += len(r) * q; z[1].append(f'{b} {len(r) * q}')
    with open('fab/parts_whole_robot.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow(H[:-1] + ['boards'])
        for (v, m, a, fp, n), (c, bs) in sorted(tot.items(), key=lambda x: -x[1][0]): w.writerow([c, v, m, a, P.get(m, {}).get('LCSC number', ''), fp, n, ', '.join(bs)])
    fit = [(k, z) for k, z in tot.items() if 'not fitted' not in k[4]]
    print(sum(z[0] for k, z in fit), 'parts to fit,', len({k[1] for k, z in fit}), 'products. Without a part number:', [k for k, z in fit if not k[1]])
