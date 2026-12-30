"""Specifications of the bought parts that no catalogue has: magnets, pins, rings, rod end balls, bushes, heat sink, gas membrane.
draw.py puts them on the sheets, and   python orders.py WORKDIR   writes docs/made_to_order.md, the list to ask makers with."""
import csv, json, os, re, sys
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hardware')
ROWS = [r for r in csv.DictReader(open(HW + '/products_named.csv', encoding='utf8')) if r['maker'] == 'made to order' or r['state'] == 'made to order']
MAG = 'Sintered NdFeB {g}: remanence {br} T, coercivity HcJ {hc} kA/m or more at 20 C. Certificate with the curve at {t} C. Nickel, copper, nickel 10 to 20 um, or black epoxy. '
KINDS = [
    ('curved magnets of the motors', r'curved', '+-0.05, width of the arc +0 / -0.08', 'Ground, Ra 1.6. Edges R 0.2 to 0.4',
     MAG.format(g='N42SH', br='1.28 to 1.34', hc=1592, t=120) + 'Magnetised in the direction of the thickness, all lines parallel to the middle of the arc. Half of the pieces with north on the outside, marked with a dot. Flux of the pieces of one motor within 3 %.'),
    ('ring magnets of the hand motors', r'10 pole', '+-0.03. Outside round to the bore within 0.03', 'Edges R 0.1 to 0.2',
     MAG.format(g='N50H', br='1.40 to 1.45', hc=1353, t=100) + '10 poles on the outside, radial, 36 deg each within +-1 deg. Field of the poles within 5 %.'),
    ('rings for the motor angle, many poles', r'multipole|pole pairs in one track', '+-0.05. Track round to the bore within 0.05', 'Edges R 0.1',
     'Bonded or sintered NdFeB, 0.6 T or more. One track with the pole pairs of the title on the face that looks at the chip, magnetised through the thickness. Every pole within +-0.3 deg of its place. Field 0.8 mm above the track 20 mT or more. The chip reads the angle inside one pole pair.'),
    ('rings and discs for the output angle, two poles', r'across', '+-0.05. Outside round to the bore within 0.05', 'Edges R 0.1 to 0.2',
     'Sintered or bonded NdFeB, 0.65 T or more, up to 120 C. Magnetised once straight across the diameter. North marked with a dot. Second and higher waves of the field at the chip together 1 % or less.'),
    ('planet pins', r'planet pin|^\d', 'Outside h5 or as in the table. Length +-0.05', 'Ra 0.2 or better on the outside. Ends with 0.3 x 15 deg',
     '100Cr6, hardened through, 60 to 64 HRC. DLC coating 2 to 3 um on pins that run in dry bushes. Round and straight within 0.003. Pins with a bore: bore before hardening.'),
    ('retaining rings', r'retaining ring', 'Thickness 0 / -0.06. Free diameter by the ring maker for the groove in the drawing of the mating part', 'Free of burrs',
     'Spring steel C75S or 1.4310, 440 to 580 HV. Thinner or of another diameter than the DIN sizes. A wound ring (Smalley type) with the same groove is welcome. Send the drawing of the mating part along.'),
    ('balls of the rod ends', r'spherical bearing ball', 'Ball 0 / -0.008, bore H7, width 0 / -0.05', 'Ball Ra 0.1 or better',
     '440C or 100Cr6, 58 to 62 HRC. Round within 0.003. Dry film of MoS2 5 to 10 um after grinding (the size counts with the film). Each ball goes with its rod: the seat in the rod is lapped to the ball, clearance 0.010 to 0.025.'),
    ('bushes of the waist pin', r'17 x 19', 'Bore after pressing F8 to H9. Outside r6', 'Ra 1.6',
     'iglidur J or iglidur G bar, turned. Or the catalogue bush 17 x 19, cut to length.'),
]


def spec(des):
    """(tolerance, surface, text, kind) for a part that has to be made to order, or None"""
    row = max((r for r in ROWS if r['text'] and r['text'] in des), key=lambda r: len(r['text']), default=None)
    if row is None: return None
    s = f"{row['item']} {des}"
    return next(((t, f, x, k) for k, p, t, f, x in KINDS if re.search(p, s)), None)


HEAD = """# Parts no catalogue has

These bought parts are not on sale in the size the design needs. Each one has a drawing with sizes and a 3D file in [hardware/parts](../hardware/parts). Send the drawing, the text of its group below and the quantity to two or three makers. Nobody has made any of them yet, and a maker may ask for changes.

Order one motor first: the quantities for the whole robot are in the last column.
"""
MORE = """
## Heat sink of the computer module

Goes on the bare module Jetson AGX T5000, 100 x 87 x 15.3 mm, four holes 3.5 mm at its corners. The shape is the upper part of `hardware/robot/source/computer.part.txt`: base 96 x 83 mm, height limited by the lid of the chest. The hole places have to come from the thermal design guide of NVIDIA, which needs a free account.

- Material AW-6063, base 4 mm or more, flat within 0.05 over the module, black anodised.
- Fins along the air stream, 1.0 mm thick, gap 2.0 to 2.5 mm.
- Target: 0.45 K/W or better with 8 l/s of air, so that 80 W stay below 80 C at the module with 40 C air. Two fans of 50 mm push the air through the duct.
- Four springs under the screws, force as in the guide of NVIDIA. Thermal pad or phase change film on the plate of the module.
- The maker of the heat sink has to calculate it and measure one piece.

## Gas membrane of the battery

The battery case has a window of 40 x 16 mm. In normal use the air pressure must be able to follow the weather and the cabin of a plane. If a cell vents, the window has to open before the case breaks. Round vents on sale (Donaldson Jet, for example) are 47 mm wide and open at 115 mbar or more, so they do not fit.

- Film: ePTFE on a carrier fabric, water entry 0.5 bar or more, air flow 500 l/h cm2 or more at 70 mbar, up to 125 C.
- Frame: acrylic foam tape 2.5 mm wide around the window. A cross is cut half way through the carrier from the outside so that it tears there.
- Opens fully between 50 and 150 mbar.
- Test before the first use: glue 10 pieces on an empty case, raise the air pressure by 10 mbar per second, write down the pressure at which each opens. All 10 have to be in the range. Then 2 more after 100 changes between 0 and 60 C.
- The case has to hold 1 bar without breaking. Test an empty one with water, not with air.
- **A battery expert has to agree with the size of the window.** Two cells in thermal runaway give off many litres of hot gas within seconds.
"""


def main(W):
    import mates
    P = mates.load(W); FE = json.load(open(W + '/features.json')); G = {}
    for k, D in FE.items():
        s, n = k.split('/'); I = mates.info(HW, s, P[s, n]['file'])
        if I['spec'] and not n.startswith('l_'): G.setdefault(I['spec'][3], []).append((k, I, D))
    N = {'motor_L': 2, 'motor_F': 3, 'motor_M': 11, 'motor_S': 7, 'motor_XS': 3, 'motor_W': 4, 'finger_motor': 22, 'palm_motor': 10, 'robot': 1, 'hand': 2}; o = [HEAD]
    for kind, _, tol, surf, text in KINDS:
        if kind not in G: continue
        o.append(f'\n## {kind[0].upper() + kind[1:]}\n\n{text}\n\nTolerance: {tol}. Surface: {surf}.\n\n| Part | Size | Material in the design | Pieces in one | Pieces for the robot | Drawing |\n|---|---|---|---:|---:|---|')
        for k, I, D in sorted(G[kind]):
            s, n = k.split('/'); q = int(D['pieces'] + D['mirrored']) * I['each']
            o.append(f"| {I['title']} | {I['des'].replace('|', ' ')} | {I['material']} | {q} | {q * N[s]} | [{k}](../hardware/parts/{k}.pdf) |")
    open(os.path.join(HW, '../docs/made_to_order.md'), 'w', encoding='utf8').write('\n'.join(o) + '\n' + MORE); print({k: len(v) for k, v in G.items()})


if __name__ == '__main__': main(sys.argv[1])
