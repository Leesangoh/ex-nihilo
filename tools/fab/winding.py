"""Which coil belongs to which phase, for every motor: hardware/joint_motors/winding.csv and docs/winding.md. Star of slots, one coil per tooth.    python winding.py"""
import csv, math, os
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); W = {r['motor']: r for r in csv.DictReader(open(R + '/hardware/joint_motors/magnet_wire.csv'))}
POLES = dict(L=42, F=42, M=28, S=28, XS=14, W=10, finger=10, palm=10); rows = []; doc = []
for m, P in POLES.items():
    w = W[m]; Q = int(w['slots']); par = int(w['groups_in_parallel']); a = np.arange(Q) * P / 2 * 360 / Q % 360; lab = []
    for v in a:                                                                                # six belts of 60 degrees: A, C reversed, B, A reversed, C, B reversed
        k = int(((v + 30) % 360) // 60); lab.append([('A', 1), ('C', -1), ('B', 1), ('A', -1), ('C', 1), ('B', -1)][k])
    kw = {}
    for f in 'ABC': z = sum(s * np.exp(1j * math.radians(v)) for (q, s), v in zip(lab, a) if q == f); n = sum(q == f for q, _ in lab); kw[f] = (abs(z) / n, math.degrees(np.angle(z)), n)
    assert all(k[2] == Q // 3 for k in kw.values()), (m, kw); assert max(k[0] for k in kw.values()) - min(k[0] for k in kw.values()) < 1e-9; d1, d2 = (kw['B'][1] - kw['A'][1]) % 360, (kw['C'][1] - kw['B'][1]) % 360; assert abs(d1 - 120) < 1e-6 and abs(d2 - 120) < 1e-6, (m, d1, d2)
    groups = {f: [] for f in 'ABC'}
    for f in 'ABC':
        T = [i for i, (q, _) in enumerate(lab) if q == f]; pairs = []; used = set()
        for i in T:
            if i in used: continue
            j = (i + 1) % Q if (i + 1) % Q in T else (i - 1) % Q; pairs.append((j, i) if (j + 1) % Q == i else (i, j)); used |= {i, j}
        G = [pairs[g::par] for g in range(par)]; E = [sum(lab[i][1] * np.exp(1j * math.radians(a[i])) for p in g for i in p) for g in G]; assert max(abs(e - E[0]) for e in E) < 1e-9, (m, 'groups are not equal'); groups[f] = [[f"{i + 1}{'+' if lab[i][1] > 0 else '-'}" for p in g for i in p] for g in G]
    seq = ' '.join(f"{q}{'+' if s > 0 else '-'}" for q, s in lab); wire = f"{w['turns_per_tooth']} turns, {w['wires_side_by_side']} wires side by side, {w['bare_diameter_mm']} mm ({w['over_enamel_mm']} over enamel)"
    rows.append([m, Q, P, seq, *[' | '.join(' '.join(g) for g in groups[f]) for f in 'ABC'], w['turns_per_tooth'], w['wires_side_by_side'], w['bare_diameter_mm'], w['layers'], f"{kw['A'][0] * abs(math.sin(math.pi * P / 2 / Q)):.3f}", w['resistance_phase_20C_ohm']])
    doc.append(f"\n## Motor {m}\n\n{Q} teeth, {P} magnets. {wire}. Layers in the slot from the tooth outwards: {w['layers']}. One phase has {w['resistance_phase_20C_ohm']} ohm at 20 C.\n\n| Tooth | " + ' | '.join(str(i + 1) for i in range(min(Q, 12))) + ' |\n|---|' + '---|' * min(Q, 12) + ''.join('\n| ' + (f'{b + 1} to {b + 12}' if Q > 12 else 'coil') + ' | ' + ' | '.join(seq.split()[b:b + 12]) + ' |' for b in range(0, Q, 12)) + '\n\n' + '\n'.join(f"- {f}: " + ('one row of coils: ' if len(groups[f]) == 1 else f'{len(groups[f])} rows side by side: ') + ', and '.join(' '.join(g) for g in groups[f]) for f in 'ABC') + '\n')
w = csv.writer(open(R + '/hardware/joint_motors/winding.csv', 'w', newline=''), lineterminator='\n'); w.writerow(['motor', 'teeth', 'magnets', 'coil on tooth 1, 2, 3 ...', 'phase A, teeth in series | second group', 'phase B', 'phase C', 'turns on a tooth', 'wires side by side', 'bare wire mm', 'layers', 'winding factor', 'resistance of a phase ohm']); w.writerows(rows)
open(R + '/docs/winding.md', 'w').write('''# Winding the motors

For the shop that winds the stators. Wire sizes, lengths and weights: [magnet_wire.csv](../hardware/joint_motors/magnet_wire.csv). The same tables for a machine: [winding.csv](../hardware/joint_motors/winding.csv). Calculated, never wound.

- Every tooth carries one coil. Look at the stator from the side where the wires come out and count the teeth clockwise. Tooth 1 is free to choose.
- **+** means: seen from the air gap, the wire goes round the tooth clockwise. **-** means the other way round.
- A row is wound in series: the end of one coil goes to the start of the next, in the order written here. A row starts at the phase wire and ends at the star point.
- Motors with two rows for a phase: both starts go to the same phase wire, both ends to the star point.
- Star point: the ends of A, B and C are soldered together inside the motor and insulated. No wire of it comes out.
- Enamel: grade 2, class 200, polyester imide with a coat of polyamide imide. Slot insulation: aramid or polyimide 0.15 mm, or powder coating 0.2 mm. Both core ends need it too.
- Three switches PTC 130 C, one in each phase, and one PT1000 go into the winding heads where the part `coils` shows them. Impregnate after the tests below.
- **EXPERT, motor winder:** S and XS have no room to spare in the slot. Wind one test tooth first.

Tests before the stator goes into the housing:

1. Resistance of A to B, B to C, C to A with a milliohm meter: twice the value of the table, all three within 3 %.
2. 500 V DC between winding and core for one minute: more than 100 megohm. High voltage test 1,000 V AC for one second.
3. Surge test, if the shop has one: the three curves lie on each other.
4. Later, with the rotor in: turn the shaft by hand or with a drill and look at the three voltages. They have the same height and are 120 degrees apart. If the motor turns the wrong way, that is no fault: the first set-up finds the direction.
''' + ''.join(doc)); [print(r[0], r[1], r[2], r[11], '|', r[4]) for r in rows]
