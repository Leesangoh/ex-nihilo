"""One A3 sheet for each made part: views, a section, a table of all holes and round seats with thread or fit, and a title block. Needs what mates.py wrote.
    python draw.py WORKDIR [set/part ...]"""
import collections, csv, json, math, os, re, sys
import numpy as np, trimesh
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.HLRBRep import HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Curve
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3
from step_features import read, feats, st
from iso286 import lim
MM = 72 / 25.4; W, H = A3[1] / MM, A3[0] / MM                       # 420 x 297
def lines(shape, o, x, z):
    """visible edges, seen from +z, x to the right. Returns [(N,2)] in mm"""
    a = HLRBRep_PolyAlgo(); a.Load(shape); a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(*map(float, o)), gp_Dir(*map(float, z)), gp_Dir(*map(float, x))))); a.Update(); h = HLRBRep_PolyHLRToShape(); h.Update(a); L = []
    for g in (h.VCompound, h.Rg1LineVCompound, h.OutLineVCompound):
        try: c = g()
        except Exception: continue
        if c is None or c.IsNull(): continue
        if g == h.Rg1LineVCompound: continue
        e = TopExp_Explorer(c, TopAbs_EDGE)
        while e.More():
            k = BRepAdaptor_Curve(st(TopoDS, 'Edge')(e.Current())); p, q = k.Value(k.FirstParameter()), k.Value(k.LastParameter()); L.append(((p.X(), p.Y()), (q.X(), q.Y()))); e.Next()
    return L
def mesh(shape):
    V, F, n = [], [], 0; e = TopExp_Explorer(shape, TopAbs_FACE)
    while e.More():
        f = st(TopoDS, 'Face')(e.Current()); l = TopLoc_Location(); t = st(BRep_Tool, 'Triangulation')(f, l)
        if t is not None:
            tr = l.Transformation(); P = [t.Node(i + 1).Transformed(tr) for i in range(t.NbNodes())]; V += [(p.X(), p.Y(), p.Z()) for p in P]; r = f.Orientation() == TopAbs_REVERSED
            for i in range(t.NbTriangles()): a, b, c = t.Triangle(i + 1).Get(); F.append((n + a - 1, n + (c if r else b) - 1, n + (b if r else c) - 1))
            n += len(P)
        e.Next()
    m = trimesh.Trimesh(np.array(V), np.array(F), process=False); m.merge_vertices(digits_vertex=5); return m
def frame(f, F):
    """own axes of the sheet: z along the most important axis of the part"""
    w = collections.Counter()
    for c in F: d = np.array(c['d']); w[tuple(np.round(d, 3) + 0.)] += c['r'] * (c['b'] - c['a']) * c['turn'] * (3 if c['fit'] and c['fit'][0] in 'HGKMNRPhgkjnmfe' and c['fit'] != 'H13' else 1)
    for *n, a in f['planes'][:6]: w[tuple(np.round(n, 3) + 0.)] += a * .12
    z = np.array(w.most_common(1)[0][0]) if w else np.array([0, 0, 1.]); z = z / np.linalg.norm(z); best = None
    for n in [np.array(k) for k, _ in w.most_common(12)] + [np.eye(3)[i] for i in (2, 0, 1)]:
        n = n / np.linalg.norm(n)
        if abs(n @ z) < .02: best = n; break
    if best is None: best = np.eye(3)[np.argmin(abs(z))]
    y = best - (best @ z) * z; y /= np.linalg.norm(y); y = y if y[np.argmax(abs(y))] > 0 else -y; x = np.cross(y, z); return np.stack([x, y, z])
def snap(v): return round(v, 1) if abs(v - round(v, 1)) < .06 else v
def num(v): return f'{v:.2f}'.rstrip('0').rstrip('.') if abs(v) >= .005 else '0'
def um(v): return f'{v / 1000:+.4f}'.rstrip('0').rstrip('.') if v else '0'
class Sheet:
    def __init__(s, path): s.c = canvas.Canvas(path, pagesize=(W * MM, H * MM), pageCompression=1); s.c.setLineCap(1)
    def line(s, x1, y1, x2, y2, w=.18, dash=None, col=0): s.c.setLineWidth(w * MM); s.c.setDash(*( ([d * MM for d in dash], 0) if dash else ([], 0))); s.c.setStrokeGray(col); s.c.line(x1 * MM, y1 * MM, x2 * MM, y2 * MM)
    def text(s, x, y, t, h=2.5, a='l', bold=False, rot=0, col=0):
        c = s.c; c.saveState(); c.translate(x * MM, y * MM); c.rotate(rot); c.setFillGray(col); c.setFont('Helvetica-Bold' if bold else 'Helvetica', h * MM * 1.35); getattr(c, dict(l='drawString', c='drawCentredString', r='drawRightString')[a])(0, 0, t); c.restoreState()
    def width(s, t, h, bold=False): return s.c.stringWidth(t, 'Helvetica-Bold' if bold else 'Helvetica', h * MM * 1.35) / MM
    def segs(s, L, f, w):
        c = s.c; c.setLineWidth(w * MM); c.setDash([], 0); c.setStrokeGray(0); p = c.beginPath(); last = None
        for a, b in L:
            a, b = f(a), f(b)
            if last is None or abs(last[0] - a[0]) + abs(last[1] - a[1]) > 1e-3: p.moveTo(round(a[0] * MM, 2), round(a[1] * MM, 2))
            p.lineTo(round(b[0] * MM, 2), round(b[1] * MM, 2)); last = b
        c.drawPath(p, stroke=1, fill=0)
    def balloon(s, x, y, t, tx, ty):
        s.line(x, y, tx, ty, .13); s.c.setFillGray(1); s.c.setStrokeGray(0); s.c.setLineWidth(.18 * MM); s.c.setDash([], 0); s.c.circle(tx * MM, ty * MM, 2.6 * MM, stroke=1, fill=1); s.text(tx, ty - .95, t, 2.1, 'c', True); s.c.setFillGray(0); s.c.circle(x * MM, y * MM, .35 * MM, stroke=0, fill=1)
    def dim(s, x1, x2, y, t, vert=False):
        if vert: s.line(y, x1, y, x2, .13); [s.line(y - 1, q, y + 1, q, .13) for q in (x1, x2)]; [s.arrow(y, q, 0, w) for q, w in ((x1, -1), (x2, 1))]; s.text(y - .8, (x1 + x2) / 2, t, 2.5, 'c', rot=90)
        else: s.line(x1, y, x2, y, .13); [s.line(q, y - 1, q, y + 1, .13) for q in (x1, x2)]; [s.arrow(q, y, w, 0) for q, w in ((x1, -1), (x2, 1))]; s.text((x1 + x2) / 2, y + .8, t, 2.5, 'c')
    def arrow(s, x, y, dx, dy):
        c = s.c; p = c.beginPath(); p.moveTo(x * MM, y * MM); p.lineTo((x - 2 * dx - .35 * dy) * MM, (y - 2 * dy - .35 * dx) * MM); p.lineTo((x - 2 * dx + .35 * dy) * MM, (y - 2 * dy + .35 * dx) * MM); p.close(); c.setFillGray(0); c.drawPath(p, stroke=0, fill=1)
SOFTM = re.compile('TPU|polyurethane|PA12|PC-ABS|PA66|rubber|Polycarbonate|silicone|PEEK|POM|Bayblend', re.I)
def process(I):
    """general tolerance and surface by the way the part is made"""
    if I.get('spec'): return I['spec'][:3]
    m, mat = I['made'].lower(), I['material']
    if 'dmls' in m: return 'Print ISO/ASTM 52902 +-0.2 up to 100 mm, +-0.3 above. Machined faces ISO 2768-mK', 'As printed, blasted Ra 10 or less. Machined faces Ra 3.2', 'Stress relief before it leaves the plate. 0.5 mm of stock on every seat, thread and motor face'
    if 'injection' in m or 'thermoform' in m: return 'Moulding ISO 20457 TG6. Surface by the 3D file, profile 0.4', 'Visible side Ra 0.8, other side Ra 3.2', 'Draft 1 deg if the 3D file has none. Gates and pins on the inner side'
    if 'sls' in m or m.startswith('print'): return 'Print +-0.3 up to 100 mm, +-0.4 above', 'As printed, smoothed', ''
    if 'mold' in m or 'form' in m: return 'Moulded rubber ISO 3302-1 class M3', 'Free of voids', ''
    if 'laser' in m: return 'Cut ISO 9013-1 class 1, bends +-0.5 deg', 'Edges free of burrs', ''
    if 'stamp' in m: return 'Laser or stamped, +-0.03', 'Burr 0.02 or less', 'Stack bonded, not welded'
    if 'coil' in m or 'wind' in m: return 'By the winding sheet', '', 'See magnet_wire.csv'
    if SOFTM.search(mat): return 'ISO 2768-m', 'Ra 3.2', ''
    return 'ISO 2768-mK', 'Ra 3.2 all over. Faces with a fit Ra 0.8', ''
HEAT = [('4340', 'Harden and temper to 36 to 40 HRC, unless the part file says more'), ('18Ni300', 'Age 490 C, 6 h, 52 to 54 HRC'), ('20CrMnTi', 'Case harden 0.4 to 0.6 mm deep (module 0.5 and less: 0.1 to 0.2), 58 to 62 HRC, core 33 to 42 HRC'), ('18CrNiMo7', 'Case harden 58 to 62 HRC. Depth 0.12 x module, at most 0.5 mm. Core 35 to 42 HRC'), ('17-4PH', 'H900, 40 to 44 HRC'), ('100Cr6', 'Harden to 58 to 62 HRC'), ('Ti-6Al-4V', 'Annealed. No sharp marks'), ('7075', 'T651 plate or T6 bar. Not welded'), ('Scalmalloy', 'Age 325 C, 4 h, yield 450 MPa or more on a sample bar'), ('AZ80', 'T5. Fire rules for magnesium chips'), ('6061', 'T6 or T651')]
def sheet(k, P, I, D, out):
    f = feats(P['path']); s = read(P['path']); size = max(np.array(f['box'][3:]) - f['box'][:3]); st_ = BRepMesh_IncrementalMesh(s, max(.02, size / 900), False, .25, True); F = D['features']; A = frame(f, F); m = mesh(s); V = m.vertices @ A.T; lo, hi = V.min(0), V.max(0); ctr = (lo + hi) / 2
    main = [c for c in F if abs(np.array(c['d']) @ A[2]) > .999 and c['turn'] > .9]; datum = None
    if main: b = max(main, key=lambda c: c['r'] * (c['b'] - c['a']) * (4 if c['fit'] and c['fit'] != 'H13' and not c['note'].startswith('thread') else 1)); datum = A @ np.array(b['o'])
    O = np.array([datum[0], datum[1], lo[2]]) if datum is not None and b['r'] > .12 * max(hi[0] - lo[0], hi[1] - lo[1]) else lo.copy(); onaxis = O[0] != lo[0] or O[1] != lo[1]
    S = Sheet(out); S.c.setTitle(k); S.line(8, 8, W - 8, 8, .5); S.line(W - 8, 8, W - 8, H - 8, .5); S.line(W - 8, H - 8, 8, H - 8, .5); S.line(8, H - 8, 8, 8, .5)
    ex, ey, ez = hi - lo; TX = 236.                                                    # drawing area is left of TX
    aw, ah = TX - 8 - 26, H - 16 - 26; scales = [20, 10, 5, 4, 2, 1, .5, .4, .2, .1]; sc = next((q for q in scales if (ex + ez) * q + 34 <= aw and (ey + ez) * q + 34 <= ah), .1)
    gx, gy = (aw - (ex + ez) * sc) / 3, (ah - (ey + ez) * sc) / 3; fx, fy = 8 + 18 + gx, 8 + 18 + gy; sx, ty = fx + ex * sc + gx + 4, fy + ey * sc + gy + 4
    front = lambda p: (fx + (p[0] - lo[0]) * sc, fy + (p[1] - lo[1]) * sc); side = lambda p: (sx + (hi[2] - p[2]) * sc, fy + (p[1] - lo[1]) * sc); top = lambda p: (fx + (p[0] - lo[0]) * sc, ty + (hi[2] - p[2]) * sc) if False else (fx + (p[0] - lo[0]) * sc, ty + (p[2] - lo[2]) * sc)
    z0 = np.zeros(3)
    S.segs(lines(s, z0, A[0], A[2]), lambda p: (fx + (p[0] - lo[0]) * sc, fy + (p[1] - lo[1]) * sc), .3)
    S.segs(lines(s, z0, A[0], -A[1] if False else A[1]) if False else lines(s, z0, A[0], np.cross(A[0], A[2])), lambda p: (fx + (p[0] - lo[0]) * sc, ty + (p[1] - lo[2]) * sc), .3)
    # section through the datum, seen from the right: z to the left, y up
    cx = O[0] if onaxis else ctr[0]
    try: sec = m.section(plane_origin=A.T @ np.array([cx + 1e-3, 0, 0]), plane_normal=A[0])
    except Exception: sec = None
    if sec is not None:
        Lp = [np.array([side(A @ q) for q in d]) for d in sec.discrete]; c = S.c; c.saveState(); p = c.beginPath()
        for q in Lp: p.moveTo(q[0][0] * MM, q[0][1] * MM); [p.lineTo(a * MM, b_ * MM) for a, b_ in q[1:]]; p.close()
        c.clipPath(p, stroke=0, fill=0, fillMode=0); c.setLineWidth(.1 * MM); c.setStrokeGray(.35); q = c.beginPath(); a0 = sx - 5
        while a0 < sx + ez * sc + ey * sc + 5: q.moveTo(a0 * MM, (fy - 2) * MM); q.lineTo((a0 - ey * sc - 4) * MM, (fy + ey * sc + 2) * MM); a0 += 1.6
        c.drawPath(q, stroke=1, fill=0); c.restoreState()
        S.segs([(q[i], q[i + 1]) for q in Lp for i in range(len(q) - 1)], lambda p: p, .35)
    X = fx + (cx - lo[0]) * sc; S.line(X, fy - 5, X, fy + ey * sc + 5, .18, (6, 1.2, 1, 1.2), .3); S.text(X - 2.4, fy + ey * sc + 4, 'A', 3, 'c', True); S.text(X - 2.4, fy - 6, 'A', 3, 'c', True); S.text(sx + ez * sc / 2, fy + ey * sc + 4, 'A-A', 3, 'c', True)
    if onaxis: Y = fy + (O[1] - lo[1]) * sc; S.line(fx - 4, Y, fx + ex * sc + 4, Y, .13, (6, 1.2, 1, 1.2), .3); S.line(sx - 3, Y, sx + ez * sc + 3, Y, .13, (6, 1.2, 1, 1.2), .3)
    S.dim(fx, fx + ex * sc, fy - 15, num(snap(ex))); S.dim(fy, fy + ey * sc, fx - 14, num(snap(ey)), True); S.dim(sx, sx + ez * sc, fy - 15, num(snap(ez)))
    # small view from the corner
    iv = np.array([1, .8, .9]); iv = A.T @ (iv / np.linalg.norm(iv)); ix = np.cross(A[1] if abs(iv @ A[1]) < .95 else A[2], iv); ix /= np.linalg.norm(ix); iy = np.cross(iv, ix); I2 = np.stack([m.vertices @ ix, m.vertices @ iy], 1); a, b2 = I2.min(0), I2.max(0); bx, by, bw, bh = sx + 2, ty + 2, TX - sx - 8, H - 12 - ty - 6
    if bw > 18 and bh > 18: q = min(bw / (b2 - a)[0], bh / (b2 - a)[1]) * .96; S.segs(lines(s, z0, ix, iv), lambda p: (bx + (p[0] - a[0]) * q, by + (p[1] - a[1]) * q), .18)
    # table of round faces
    G = collections.OrderedDict()
    for c in sorted(F, key=lambda c: (abs(abs(np.array(c['d']) @ A[2]) - 1) > .001, c['inner'], -c['r'])):
        G.setdefault((tuple(np.round(A @ np.array(c['d']), 3) + 0.), c['inner'], round(c['r'], 3), round(c['b'] - c['a'], 2), c['fit'], c['note'] if c['fit'] else ''), []).append(c)
    rows = []; tags = []
    for n, ((d, inner, r, L, fit, note), C) in enumerate(G.items()):
        T = f'{n + 1}'; d = np.array(d); ax = int(np.argmax(abs(d))) if max(abs(d)) > .999 else None; Q = [A @ (np.array(c['o']) + np.array(c['d']) * (c['a'] + c['b']) / 2) - O for c in C]; size_ = f'{num(2 * r)}'
        if note.startswith('thread'): spec = note.replace('thread ', ''); size_ = f'{fit}'
        elif fit == 'H13': spec = 'H13'
        elif fit: l_, u_ = lim(2 * r, fit); spec = f'{fit}  {um(u_)} / {um(l_)}'
        else: spec = '+-0.05' if False else 'general'
        if ax is None: pos = 'axis at ' + ', '.join(f'{math.degrees(math.acos(min(1, abs(v)))):.1f}' for v in d) + ' deg to X, Y, Z'
        else:
            i, j = [q for q in (0, 1, 2) if q != ax]; UV = np.array([[q[i], q[j]] for q in Q]); R = np.hypot(*UV.T); nm = 'XYZ'
            if len(C) > 2 and np.ptp(R) < .03 and R.mean() > .2: an = np.sort(np.degrees(np.arctan2(UV[:, 1], UV[:, 0])) % 360); gap = np.diff(np.r_[an, an[0] + 360]); pos = f'on dia {num(2 * R.mean())}, ' + (f'first at {an[0]:.1f} deg, even' if np.ptp(gap) < .15 else 'at ' + ' '.join(f'{q:.1f}' for q in an[:10]) + ' deg')
            elif np.hypot(*UV[0]) < .01 and len(C) == 1: pos = 'on the datum axis' if onaxis and ax == 2 else f'{nm[i]} 0, {nm[j]} 0'
            else: pos = '  '.join(f'({num(u)}, {num(v)})' for u, v in UV[:8]) + (f'  and {len(UV) - 8} more' if len(UV) > 8 else ''); pos = f'{nm[i]}{nm[j]} ' + pos
            pos += f'.  {nm[ax]} {num(min(A[ax] @ (np.array(c["o"]) + np.array(c["d"]) * q) for c in C for q in (c["a"], c["b"])) - O[ax])} to {num(max(A[ax] @ (np.array(c["o"]) + np.array(c["d"]) * q) for c in C for q in (c["a"], c["b"])) - O[ax])}'
        rows.append((T, str(len(C)), ('hole ' if inner else 'round ') + size_, spec, num(L), pos, note if fit and not note.startswith('thread') else '')); tags.append((T, ax, C, r, fit))
    for j_, (sx_, sy_, sz_, r_s, in_, ar) in enumerate(q for q in f.get('sph', []) if q[5] > 5 and 1.5 < q[3] < 40):
        p_ = A @ np.array([sx_, sy_, sz_]) - O; seat = in_ and any(abs(2 * r_s - b_) < .06 for b_ in (7, 10, 12, 13, 14)); rows.append((f'S{j_ + 1}', '1', ('ball seat ' if in_ else 'ball ') + num(2 * r_s), 'lapped' if seat else '0 / -0.008' if I.get('spec') else 'general', '', 'centre XYZ (' + ', '.join(num(v) for v in p_) + ')', 'clearance to its own ball 0.010 to 0.025' if seat else ''))
    show = [t for t in tags if t[1] in (0, 1, 2)]; used = collections.defaultdict(list)
    for T, ax, C, r, fit in sorted(show, key=lambda t: (not t[4], -t[3]))[:34]:
        p = A @ (np.array(C[0]['o']) + np.array(C[0]['d']) * C[0]['b']); view, box = (front, (fx, fy, ex * sc, ey * sc)) if ax == 2 else (top, (fx, ty, ex * sc, ez * sc)) if ax == 1 else (side, (sx, fy, ez * sc, ey * sc)); q = view(p); ang = math.atan2(q[1] - box[1] - box[3] / 2, q[0] - box[0] - box[2] / 2 + 1e-6)
        if ax == 2 and r * sc > 1.5: q = (q[0] + r * sc * math.cos(ang), q[1] + r * sc * math.sin(ang))
        best = None
        for t in range(48):
            an = ang + (t // 2 + t % 2) * (1 if t % 2 else -1) * .13; ux, uy = math.cos(an), math.sin(an); L_ = min((box[2] / 2 + 6) / max(abs(ux), 1e-6), (box[3] / 2 + 6) / max(abs(uy), 1e-6)); c_ = (box[0] + box[2] / 2 + ux * L_, box[1] + box[3] / 2 + uy * L_)
            if all(math.hypot(c_[0] - a_[0], c_[1] - a_[1]) > 5.6 for a_ in used['all']) and 11 < c_[0] < TX - 4 and 11 < c_[1] < H - 11: best = c_; break
        if best: used['all'].append(best); S.balloon(*q, T, *best)
    x0 = TX + 2; cols = [0, 7, 14, 35, 70, 82]; y = H - 14; S.line(TX, 8, TX, H - 8, .35); S.text(x0, y, 'HOLES AND ROUND FACES (mm)', 2.6, bold=True); y -= 5
    for c_, t in zip(cols, ('No', 'Qty', 'Size', 'Thread, fit, limits', 'Length', 'Place')): S.text(x0 + c_, y, t, 1.9, bold=True)
    y -= 1.2; S.line(TX, y, W - 8, y, .18); y -= 3.4; left = 0; h = 1.75
    for r_ in rows:
        words = (r_[5] + ('.  ' + r_[6] if r_[6] else '')).split(' '); L_ = ['']
        for w_ in words:
            if S.width(L_[-1] + ' ' + w_, h) > W - 10 - x0 - cols[5]: L_.append('')
            L_[-1] += (' ' if L_[-1] else '') + w_
        if y - (len(L_) - 1) * 2.7 < 92: left += 1; continue
        for c_, t in zip(cols, r_[:5]): S.text(x0 + c_, y, t, h, bold=c_ == 0)
        for i, t in enumerate(L_): S.text(x0 + cols[5], y - i * 2.7, t, h)
        y -= len(L_) * 2.7 + .9
    lv = [collections.Counter() for _ in range(3)]
    for *n, h_, a_ in f['levels']:
        d = A @ np.array(n); ax = int(np.argmax(abs(d)))
        if abs(d[ax]) > .9995 and a_ > .3: lv[ax][round(float(h_ * np.sign(d[ax]) - O[ax]), 2) + 0.] += a_
    tx = ['Flat faces across ' + 'XYZ'[i] + ' at: ' + ', '.join(num(q) for q in sorted(k_ for k_, _ in c_.most_common(16))) + (f' and {len(c_) - 16} more' if len(c_) > 16 else '') for i, c_ in enumerate(lv) if c_]
    y -= 1.5
    for t in reversed(tx):
        L_ = ['']
        for w_ in t.split(' '):
            if S.width(L_[-1] + ' ' + w_, h) > W - 12 - x0: L_.append('   ')
            L_[-1] += (' ' if L_[-1].strip() else '') + w_
        if y - (len(L_) - 1) * 2.7 < 92: break
        for i, q in enumerate(L_): S.text(x0, y - i * 2.7, q, h)
        y -= len(L_) * 2.7 + .9
    if left: S.text(x0, 89.5, f'{left} more kinds of holes stand in features.csv of this set', 1.9, bold=True)
    gt, ra, ex_ = process(I); mat = I['material']; heat = next((t for m_, t in HEAT if m_ in mat), ''); bxs = [('General tolerance', gt), ('Surface', ra), ('Making', re.sub(r'"', '', I['made'])), ('Heat', heat if 'heat' in I['made'] or 'age' in heat.lower() or 'T6' in heat or 'Annealed' in heat else ''), ('Notes', ' '.join(q for q in (ex_, 'Everything not on this sheet comes from the STEP file, which rules for shape. Break outer edges 0.2 to 0.4. Inner corners at least R0.5 where the 3D file shows them sharp, unless a part sits in the corner.' if not SOFTM.search(mat) else 'Everything not on this sheet comes from the STEP file, which rules for shape.', 'Seats with a fit: round and straight within half of their tolerance, coaxial to each other within 0.02.' if any(c['fit'] and c['fit'] != 'H13' and not c['note'].startswith('thread') for c in F) else '', 'Teeth: see gears.csv.' if I['gear'] else '') if q))]
    y = 85; S.line(TX, y + 2, W - 8, y + 2, .35)
    for a_, t in bxs:
        if not t: continue
        S.text(x0, y - 1.6, a_, 1.9, bold=True); L_ = ['']
        for w_ in t.split(' '):
            if S.width(L_[-1] + ' ' + w_, 1.9) > W - 10 - x0 - 27: L_.append('')
            L_[-1] += (' ' if L_[-1] else '') + w_
        for i, q in enumerate(L_): S.text(x0 + 27, y - 1.6 - i * 2.9, q, 1.9)
        y -= len(L_) * 2.9 + 1.2
    S.line(TX, 40, W - 8, 40, .35); S.text(x0, 34, I['title'], 3.6, bold=True); S.text(x0, 29.4, f'EX NIHILO   {k}', 2.5); S.text(x0, 25, f'Material: {mat}', 2.3); rho = float(I['rho']) if I['rho'] else dict([('7075', .00281), ('6061', .0027), ('Ti-6', .00443), ('PA12', .00101), ('PC-ABS', .00115), ('TPU', .0012)]).get(next((q for q in ('7075', '6061', 'Ti-6', 'PA12', 'PC-ABS', 'TPU') if q in mat), ''), .00785 if 'steel' in mat.lower() else 0)
    S.text(x0, 21, f"Pieces per {'motor' if 'motor' in k else 'hand' if k.startswith('hand/') else 'robot'}: {D['total']}" + (f"  ({D['plain']} as drawn, {D['mirr']} mirrored)" if D['mirr'] else '') + (f'      Weight {f["volume"] * rho:.1f} g' if rho else ''), 2.3); S.text(x0, 17, f'Scale {num(sc)}:1' if sc >= 1 else f'Scale 1:{num(1 / sc)}', 2.3); S.text(x0 + 30, 17, 'Third angle, mm. Zero: ' + ('datum axis and lowest face' if onaxis else 'left, lowest corner of each view'), 2.3)
    S.line(TX, 14.5, W - 8, 14.5, .18); S.text(x0, 10.4, 'DRAFT made by a program. Nobody checked it. Checked by:', 2.2, bold=True); S.text(W - 10, 10.4, 'CAD: STEP file of the same name', 2, 'r'); S.c.save(); return left, len(rows)
if __name__ == '__main__':
    import mates
    D_ = sys.argv[1]; HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../hardware'); P = mates.load(D_); FE = json.load(open(D_ + '/features.json')); pick = sys.argv[2:]
    for k in pick or sorted(FE):
        s, n = k.split('/'); I = mates.info(HW, s, P[s, n]['file']); D = FE[k]; D.setdefault('total', int(D['pieces'] + D['mirrored'])); D.setdefault('plain', int(D['pieces'])); D.setdefault('mirr', int(D['mirrored'])); os.makedirs(f'{D_}/pdf/{s}', exist_ok=True); print(k, sheet(k, P[s, n], I, D, f'{D_}/pdf/{s}/{n}.pdf'), flush=True)
