"""Tools for putting the motors together, drawn by rule from the sizes of the motors:
  comb     a ring with thin teeth. It holds the magnets apart while the glue sets
  holder   goes on the rotor plate with the six bell screws (5 mm longer ones) and carries it on an M12 rod
  ring, plate   stand on the housing. A nut on the rod lets the rotor down slowly over the stator, against the pull of the magnets
python jigs.py   ->  hardware/jigs/*.step, *.stl, *.pdf, jigs.csv"""
import csv, math, os
import numpy as np
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Trsf, gp_Ax1
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hardware/jigs')
# motor: magnets, width of a magnet, circle inside the magnets, length of the magnets, height of the comb teeth, circle of the bell screws, screw, outside of the housing, outside of the rotor, thread of the bell screws
M = dict(L=(42, 6.6, 99.2, 21.0, 2.8, 23.5, 2.5, 120.4, 108.4), F=(42, 6.6, 99.2, 22.9, 2.8, 28.8, 2.5, 118.8, 108.4), M=(28, 6.7, 67.2, 34.5, 2.0, 23.4, 2.0, 82.4, 74.2), S=(28, 5.1, 51.2, 33.5, 2.0, 18.6, 2.0, 64.8, 57.8), XS=(14, 6.8, 33.2, 28.9, 1.8, 12.4, 1.6, 47.2, 40.2))
cyl = lambda d, h, z=0., x=0., y=0.: BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z), gp_Dir(0, 0, 1)), d / 2, h).Shape()
def cut(a, *B):
    for b in B: a = BRepAlgoAPI_Cut(a, b).Shape()
    return a
def fuse(a, *B):
    for b in B: a = BRepAlgoAPI_Fuse(a, b).Shape()
    return a
def turn(s, deg): t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(deg)); return BRepBuilderAPI_Transform(s, t, True).Shape()
ring_at = lambda n, d, a0=0.: [(d / 2 * math.cos(math.radians(a0 + 360 * k / n)), d / 2 * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n)]
def comb(m):
    n, w, di, L, t, *_ = M[m]; gap = math.pi * di / n - w; b = round(gap - .12, 2); od = di - .15; h = L * .6; s = cut(cyl(od, h + 6), cyl(od - 10, h + 8, -1)); tooth = BRepPrimAPI_MakeBox(gp_Pnt(od / 2 - 1, -b / 2, 6), gp_Pnt(od / 2 + t - .5, b / 2, h + 6)).Shape()
    for k in range(n): s = BRepAlgoAPI_Fuse(s, turn(tooth, 360 * k / n)).Shape()
    return cut(s, *[cyl(4, 20, -1, *p) for p in []]), f'{n} teeth, {b} mm thick, {t - .5:.1f} mm high', 'polypropylene or PA12, printed. Rub the teeth with wax so that the glue does not hold them', 1
TALL = dict(L=34, F=34, M=45, S=42, XS=39)                                          # height of rotor plate and iron ring
def holder(m):
    *_, pc, d, _, _ = M[m]; H = 8 + TALL[m] + 40; s = fuse(cyl(pc + 9, 6), cyl(14, H)); s = cut(s, *[cyl(d + .3, 8, -1, *p) for p in ring_at(6, pc)], *([] if pc < 17 + 2 * d else [cyl(2 * d + .4, 8, 3, *p) for p in ring_at(6, pc)])); s = cut(s, cut(cyl(20, H, 8), cyl(12, H + 2, 7))) ; return s, f'shank with thread M12 x 1.75 from 8 mm up, {H - 8} mm long. Six holes {d + .3:g} mm on a circle of {pc} mm', '6061-T6 or 1.4301, turned. Not magnetic', 1
def ring(m):
    *_, ho, ro = M[m]; s = cut(cyl(ho + 22, 14), cyl(ro + 2.4, 16, -1), cyl(ho + .15, 7, -1)); return cut(s, *[cyl(5., 16, -1, *p) for p in ring_at(3, ho + 11.5, 90)]), f'slides {6} mm over the housing of {ho} mm. Three threads M6', '6061-T6, turned, or PA12 with glass, printed', 1
def plate(m): *_, ho, ro = M[m]; return cut(cyl(ho + 22, 10), cyl(12.2, 12, -1), *[cyl(6.4, 12, -1, *p) for p in ring_at(3, ho + 11.5, 90)]), 'hole 12.2 mm for the rod. Three holes for M6', '6061-T6, 10 mm', 1
if __name__ == '__main__':
    import draw, mates
    from step_features import feats
    os.makedirs(O, exist_ok=True); rows = []
    for m in M:
        for f in (comb, holder, ring, plate):
            s, what, mat, n = f(m); k = f'{m}_{f.__name__}'; p = f'{O}/{k}.step'; w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); w.Write(p); BRepMesh_IncrementalMesh(s, .05, False, .2, True); st = StlAPI_Writer(); st.ASCIIMode = False; st.Write(s, f'{O}/{k}.stl')
            c = feats(p); b = c['box']; F = [dict(n=i, o=q['o'], d=q['d'], a=q['a'], b=q['b'], r=q['r'], inner=q['inner'], turn=q['turn'], fit='', note='', mate='') for i, q in enumerate(c['cyl']) if q['turn'] > .6]
            for q in F:
                if f is ring and q['inner'] and abs(q['r'] - 2.5) < .01: q['fit'], q['note'] = 'M6', 'thread M6 x 1 - 6H'
                if f is holder and not q['inner'] and abs(q['r'] - 6) < .01: q['fit'], q['note'] = 'M12', 'thread M12 x 1.75 - 6g'
            I = dict(gear=False, rho='', title=f'{f.__name__} for motor {m}', material=mat, made='print' if f is comb else 'machine', other='', des=what, bought=False, spec=('+-0.05 on the teeth, else ISO 2768-m' if f is comb else 'ISO 2768-m. Shank square to the flat side within 0.05' if f is holder else 'ISO 2768-m', 'Ra 3.2', what + '. A tool, not a part of the robot.', ('jig',)), src='material "x" (density: 0.001)\n')
            draw.sheet(f'jigs/{k}', dict(path=p), I, dict(features=F, pieces=n, mirrored=0, total=n, plain=n, mirr=0), f'{O}/{k}.pdf'); os.remove(p + '.json'); rows.append([k, f.__name__, m, n, mat, what, ' x '.join(f'{b[i + 3] - b[i]:.1f}' for i in range(3))]); print(*rows[-1][:4], rows[-1][-1])
    w = csv.writer(open(O + '/jigs.csv', 'w', newline=''), lineterminator='\n'); w.writerow(['tool', 'kind', 'motor', 'pieces', 'material', 'what', 'size mm']); w.writerows(rows)
