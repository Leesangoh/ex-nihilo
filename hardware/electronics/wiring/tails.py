"""Short wires that go into the motors. The thick wires of the limbs do not fit through the wire clamps of the motors, so each motor gets a short tail that is crimped to the passing wire.
Reads harness.csv, writes tails.csv. Wire diameters: Alpha Wire data sheet (EcoWire 6715 to 6718, PTFE 2841/7)."""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); mm2 = {10: 5.26, 12: 3.31, 14: 2.08, 16: 1.31, 18: .82, 20: .52, 22: .33}
# motor: (AWG, Alpha Wire number, wire diameter, hole for the power wires, hole for the data wires), holes from *_cable_cover.part.txt
T = dict(F=(12, '6718', 2.97, 3.5, 2.3), M=(12, '6718', 2.97, 3.4, 2.1), S=(16, '6716', 2.06, 2.4, 1.7), XS=(18, '6715', 1.70, 1.7, 1.4), W=(18, '6715', 1.70, None, None))
SPLICE = [(2.63, 'P-2'), (6.64, 'P-5.5'), (10.52, 'P-8'), (16.78, 'P-14')]                     # JST, sum of the copper cross sections in mm2
r = list(csv.DictReader(open('harness.csv'))); out = []
for i, x in enumerate(r):
    if x['motor'] not in T: continue
    g, pn, d, hole, sig = T[x['motor']]; nx = r[i + 1] if i + 1 < len(r) and r[i + 1]['from'] == x['to'] else None; a = int(x['AWG, two wires']); b = int(nx['AWG, two wires']) if nx else None
    s = mm2[a] + (mm2[b] if b else 0) + mm2[g]; k = next(n for m, n in SPLICE if s <= m); assert hole is None or d <= hole
    fuse = 'this wire first passes the 20 A fuse' if nx and nx['fuse A'] != x['fuse A'] else ''
    out.append([x['to'], x['motor'], a, b or '', g, 'Alpha Wire ' + pn, d, hole or 'no clamp', 120, round(s, 2), 'JST ' + k, 2, '4 x AWG 30 PTFE, Alpha Wire 2841/7, two twisted pairs', sig or 'no clamp', 80, fuse])
with open('tails.csv', 'w', newline='') as h:
    c = csv.writer(h); c.writerow(['joint', 'motor', 'wire that arrives AWG', 'wire that leaves AWG', 'tail AWG', 'tail wire', 'its diameter mm', 'hole mm', 'length mm', 'copper in the splice mm2', 'crimp splice', 'splices', 'data and stop wires of the tail', 'their hole mm', 'length mm', 'note']); c.writerows(out)
print(len(out), 'tails'); [print(*o[:12]) for o in out[:7]]
