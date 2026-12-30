"""Flat sewing patterns of the suit, full size: patterns/*.dxf (cut line, seam line, openings, marks) and patterns/patterns.pdf (one page per piece).
The top gets the chest as it is now: where the shell of the robot stands out of the old suit, the cloth moves out with it (chest.stl).
Each piece is cut along two seams and laid flat so that its triangles change as little as possible (as rigid as possible, Liu et al. 2008).      python patterns.py"""
import csv, math, os
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, trimesh, ezdxf
from shapely.geometry import Polygon, Point, LineString
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('patterns', exist_ok=True)
ALLOW, EASE = 10., (.95, .98)          # seam allowance mm. The cloth is cut 5 % narrower and 2 % shorter than the body, so that it sits tight
STEP = 6.                              # target edge length of the working mesh, mm


def load(n): m = trimesh.load(n + '.stl'); m.merge_vertices(); return m
def smooth_push(m, shell, gap=2., it=60):
    """moves the back of the top out to the shell"""
    V = m.vertices.copy(); w = np.where((V[:, 0] < -20) & (m.vertex_normals[:, 0] < -.35) & (abs(V[:, 1]) < 150) & (V[:, 2] > 1040) & (V[:, 2] < 1400))[0]; o = np.c_[np.zeros(len(w)), V[w, 1], V[w, 2]]; d = np.tile([-1., 0, 0], (len(w), 1))
    loc, ray, _ = shell.ray.intersects_location(o, d); far = np.full(len(w), 0.); np.minimum.at(far, ray, loc[:, 0]); need = np.zeros(len(V)); need[w] = np.maximum(0, V[w, 0] - (far - gap)); E = m.edges_unique; n = len(V)
    A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); L = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A; u = need.copy()
    for _ in range(it): u = np.maximum(need, L @ u)
    for _ in range(6): u = np.maximum(need * .98, L @ u)
    V[:, 0] -= u; print('back moved out by up to', round(u.max(), 1), 'mm'); return trimesh.Trimesh(V, m.faces, process=False)
def cut(m, o, n): return m.slice_plane(o, n, cap=False)
def coarse(m):
    m = m.copy(); m.merge_vertices(); k = int(m.area / (STEP ** 2 * .433)); m = m.simplify_quadric_decimation(face_count=min(len(m.faces), k)) if k < len(m.faces) else m; m.merge_vertices(); m = max(m.split(only_watertight=False), key=lambda q: q.area); m.fix_normals(); return m
def loop(F):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); S = {(a, b) for a, b in E}; nx = {a: b for a, b in S if (b, a) not in S}; best = []
    while nx:
        a = next(iter(nx)); L = [a]
        while L[-1] in nx: L.append(nx.pop(L[-1]))
        best = max(best, L[:-1], key=len)
    return best
def flatten(m, it=60):
    """local / global solution, started from a disc"""
    V, F = m.vertices, m.faces; n = len(V); e1 = V[F[:, 1]] - V[F[:, 0]]; e2 = V[F[:, 2]] - V[F[:, 0]]; l = np.linalg.norm(e1, axis=1); x = e1 / l[:, None]; nn = np.cross(e1, e2); a2 = np.linalg.norm(nn, axis=1); y = np.cross(nn / a2[:, None], x)
    P = np.stack([np.zeros((len(F), 2)), np.c_[l, 0 * l], np.c_[(e2 * x).sum(1), (e2 * y).sum(1)]], 1); W = []; I = []; J = []
    cot = np.stack([((P[:, (i + 1) % 3] - P[:, i]) * (P[:, (i + 2) % 3] - P[:, i])).sum(1) / a2 for i in range(3)], 1).clip(.02, 20)                 # angle at corner i, for the edge opposite
    L = sp.lil_matrix((n, n)); rows, cols, vals = [], [], []
    for i in range(3):
        a, b = F[:, (i + 1) % 3], F[:, (i + 2) % 3]; c = cot[:, i]; rows += [a, b, a, b]; cols += [a, b, b, a]; vals += [c, c, -c, -c]
    L = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (n, n)).tocsr(); B = loop(F); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[B + [B[0]]], axis=0), axis=1))]; t = s[:-1] / s[-1] * 2 * np.pi; r = math.sqrt(m.area / np.pi)
    G = sp.coo_matrix((np.ones(6 * len(F)), (np.concatenate([F[:, i] for i in (0, 1, 2, 1, 2, 0)]), np.concatenate([F[:, i] for i in (1, 2, 0, 0, 1, 2)]))), (n, n)).tocsr(); G.data[:] = 1; LT = sp.diags(np.asarray(G.sum(1)).ravel()) - G; free = np.setdiff1d(np.arange(n), B); U = np.zeros((n, 2)); U[B] = r * np.c_[np.cos(t), np.sin(t)]
    U[free] = sla.splu(LT[free][:, free].tocsc()).solve(-(LT[free][:, B] @ U[B])); K = L + sp.coo_matrix(([1e-6 * L.diagonal().mean()], ([0], [0])), (n, n)); lu = sla.splu(K.tocsc())
    for _ in range(it):
        Q = U[F]; S = np.zeros((len(F), 2, 2))
        for i in range(3): a, b = (i + 1) % 3, (i + 2) % 3; S += cot[:, i, None, None] * np.einsum('fi,fj->fij', Q[:, a] - Q[:, b], P[:, a] - P[:, b])
        u, _, vt = np.linalg.svd(S); D = np.linalg.det(u @ vt); u[:, :, 1] *= np.sign(D)[:, None]; R = u @ vt; b_ = np.zeros((n, 2))
        for i in range(3):
            a, b = (i + 1) % 3, (i + 2) % 3; q = cot[:, i, None] * np.einsum('fij,fj->fi', R, P[:, a] - P[:, b]); np.add.at(b_, F[:, a], q); np.add.at(b_, F[:, b], -q)
        U = lu.solve(b_)
    Q = U[F]; M = np.einsum('fij,fjk->fik', np.stack([Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]], 2), np.linalg.inv(np.stack([P[:, 1], P[:, 2]], 2))); sv = np.linalg.svd(M)[1]; w = m.area_faces
    q = lambda v, p: float(np.interp(p, np.cumsum(w[np.argsort(v)]) / w.sum(), np.sort(v))); return U, (q(1 / sv[:, 0], .02), q(1 / sv[:, 1], .98), float(w[np.linalg.det(M) < 0].sum() / w.sum()))
def upright(U, V, up):
    """turns the flat piece so that 'up' of the body is up, and makes it right way round (outside of the cloth to the viewer)"""
    c = np.linalg.lstsq(np.c_[U - U.mean(0), np.ones(len(U))], V @ up, rcond=None)[0][:2]; a = math.atan2(c[0], c[1]); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); return (U - U.mean(0)) @ R.T
def flat_of(m, U, X):
    """place in the flat piece of points in space"""
    q, _, f = trimesh.proximity.closest_point(m, X); b = trimesh.triangles.points_to_barycentric(m.triangles[f], q); return (U[m.faces[f]] * b[..., None]).sum(1)


top = smooth_push(load('top'), load('chest')); top = cut(cut(top, [0, 0, 1032], [0, 0, 1]), [0, 0, 1412], [0, 0, -1]); Z = np.array([0, 0, 1.]); X = np.array([1., 0, 0]); PIECES = []
rect = lambda y0, y1, z0, z1, r=10: np.array([p for cx, cy, a0 in ((y1 - r, z1 - r, 0), (y0 + r, z1 - r, 90), (y0 + r, z0 + r, 180), (y1 - r, z0 + r, 270)) for p in [(cx + r * math.cos(math.radians(a0 + k * 15)), cy + r * math.sin(math.radians(a0 + k * 15))) for k in range(7)]])
back3 = lambda R: np.c_[np.full(len(R), -130.), R]
HOLES = {'top_back': {'window for the back lid, fans and stop button': rect(-73, 73, 1241, 1352, 12), 'window for key, start, lamp and sockets': rect(-54, -3, 1063, 1117, 8)}}
for nm, s in (('top_front', 1), ('top_back', -1)): PIECES.append((nm, cut(top, [-1, 0, 0], X * s), 1, 'front of trunk and arms' if s > 0 else 'back of trunk and arms'))
for side in ('left', 'right'):
    for limb in ('sleeve', 'thigh', 'shin'):
        m = load(f'{side}_{limb}'); m = cut(m, [0, 0, 402], -Z) if limb == 'shin' else cut(m, [0, 0, 748], -Z) if limb == 'thigh' else m; c = m.bounds.mean(0)
        for nm, s in (('front', 1), ('back', -1)): PIECES.append((f'{side}_{limb}_{nm}', cut(m, [c[0], 0, 0], X * s), 1, f'{nm} of the {side} {limb}'))
if __name__ == '__main__':
    from reportlab.pdfgen import canvas
    MM = 72 / 25.4; pdf = canvas.Canvas('patterns/patterns.pdf'); rows = []; total = 0
    for name, m, n, what in PIECES:
        m = coarse(m); U, (lo, hi, flip) = flatten(m); U = upright(U, m.vertices, Z); p_, q_ = U[m.faces[:, 1]] - U[m.faces[:, 0]], U[m.faces[:, 2]] - U[m.faces[:, 0]]; ar = (p_[:, 0] * q_[:, 1] - p_[:, 1] * q_[:, 0]).sum(); U[:, 0] *= 1 if ar > 0 else -1
        S = np.array(EASE); B = loop(m.faces); edge = Polygon(U[B] * S).buffer(3).buffer(-6).buffer(3).simplify(.15); assert edge.is_valid and flip < .001, (name, edge.is_valid, flip); out = edge.buffer(ALLOW, join_style=2, mitre_limit=2); out = Polygon(out.exterior); H = {}
        for t, R in HOLES.get(name, {}).items(): p = back3(R); loc, ray, _ = m.ray.intersects_location(p, np.tile([1., 0, 0], (len(p), 1)), multiple_hits=False); q = np.zeros((len(p), 3)); q[ray] = loc; assert len(set(ray)) == len(p); H[t] = flat_of(m, U, q) * S
        L3 = np.linalg.norm(np.diff(m.vertices[B + [B[0]]], axis=0), axis=1).sum(); ny = m.vertices[B]; x0, y0, x1, y1 = out.bounds
        d = ezdxf.new('R2010', units=ezdxf.units.MM); [d.layers.add(k, color=c) for k, c in (('CUT', 1), ('SEAM', 5), ('OPENING', 3), ('TEXT', 7))]; ms = d.modelspace(); sh = lambda P: [(float(a - x0), float(b - y0)) for a, b in P]
        ms.add_lwpolyline(sh(out.exterior.coords[:-1]), close=True, dxfattribs={'layer': 'CUT'}); ms.add_lwpolyline(sh(edge.exterior.coords[:-1]), close=True, dxfattribs={'layer': 'SEAM'}); [ms.add_lwpolyline(sh(h), close=True, dxfattribs={'layer': 'OPENING'}) for h in H.values()]
        # marks every 100 mm of body height on both seams: the same heights meet when front and back are sewn together
        marks = []; seam = [i for i, b in enumerate(B) if abs(m.vertices[b][0] - np.median([m.vertices[k][0] for k in B])) < 1.]
        key = m.vertices[:, 1] if name.startswith('top') else m.vertices[:, 2]; lim = (key.min(), key.max())
        for i in range(len(B)):
            a, b = B[i], B[(i + 1) % len(B)]
            for h in np.arange(math.ceil(lim[0] / 50) * 50, lim[1], 50):
                if (key[a] - h) * (key[b] - h) < 0: t = (h - key[a]) / (key[b] - key[a]); p = (U[a] * (1 - t) + U[b] * t) * S; e = U[b] - U[a]; e = np.array([e[1], -e[0]]) / np.linalg.norm(e); marks.append((p, p + e * ALLOW * .7))
        [ms.add_line(*sh([p, q]), dxfattribs={'layer': 'SEAM'}) for p, q in marks]; ms.add_text(name.replace('_', ' ') + ', outside of the cloth up, thread along the arrow', height=8, dxfattribs={'layer': 'TEXT'}).set_placement((20, (y1 - y0) / 2)); c = edge.representative_point(); ms.add_line(*sh([(c.x, c.y - 40), (c.x, c.y + 40)]), dxfattribs={'layer': 'TEXT'}); d.saveas(f'patterns/{name}.dxf')
        wd, ht = x1 - x0 + 20, y1 - y0 + 30; pdf.setPageSize((wd * MM, ht * MM)); T = lambda P: [((a - x0 + 10) * MM, (b - y0 + 10) * MM) for a, b in P]
        def poly(P, w, col, dash=()): p = pdf.beginPath(); q = T(P); p.moveTo(*q[0]); [p.lineTo(*k) for k in q[1:]]; p.close(); pdf.setLineWidth(w); pdf.setStrokeColorRGB(*col); pdf.setDash(*dash) if dash else pdf.setDash([]); pdf.drawPath(p)
        poly(out.exterior.coords[:-1], 1.2, (0, 0, 0)); poly(edge.exterior.coords[:-1], .7, (.1, .3, .8), ([6, 4], 0)); [poly(h, 1.2, (.8, .1, .1)) for h in H.values()]; pdf.setDash([])
        for p, q in marks: pdf.line(*T([p])[0], *T([q])[0])
        g = T([(c.x, c.y - 40), (c.x, c.y + 40)]); pdf.setStrokeColorRGB(0, 0, 0); pdf.line(*g[0], *g[1]); [pdf.line(*g[1], g[1][0] + s, g[1][1] - 12) for s in (-6, 6)]; pdf.setFont('Helvetica-Bold', 16); pdf.drawString(12 * MM, (ht - 9) * MM, name.replace('_', ' ')); pdf.setFont('Helvetica', 11); pdf.drawString(12 * MM, (ht - 15) * MM, f'{what}. Outside of the cloth up. Full size, this line is 100 mm:'); w = pdf.stringWidth(f'{what}. Outside of the cloth up. Full size, this line is 100 mm:', 'Helvetica', 11); pdf.line(14 * MM + w, (ht - 14) * MM, 114 * MM + w, (ht - 14) * MM); [pdf.setFont('Helvetica', 9) or pdf.drawCentredString(*T([Polygon(h).centroid.coords[0]])[0], t) for t, h in H.items()]; pdf.showPage()
        total += out.area; rows.append([name, what, f'{x1 - x0:.0f} x {y1 - y0:.0f}', f'{out.area / 100:.0f}', f'{edge.length:.0f}', f'{100 * (lo - 1):+.1f}', f'{100 * (hi - 1):+.1f}', '; '.join(H)]); print(*rows[-1])
    pdf.save(); w = csv.writer(open('patterns/pieces.csv', 'w', newline=''), lineterminator='\n'); w.writerow(['piece', 'what', 'size of the cut piece mm', 'cloth cm2', 'length of the seam line mm', 'stretch by laying flat, low end %', 'high end %', 'openings']); w.writerows(rows); print('cloth', round(total / 1e6, 2), 'm2')
