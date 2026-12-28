"""python stage.py [fit] : foreground robots of D, F, G with what they handle -> rec/actors_{D,F,G}.npz (robot links at own size, things in film units)"""
from kin import *
import hfit, heroes as H, torch, json, fit as FT
from fit import cam, slot
SOFT = fing(.95, .38, .12, .2, .28, .36, .03, .05); CUPP = fing(1.25, .4, .15, .2, .35, .40, .05, .03)
TH = lambda k: np.radians(np.interp(k, [0, 12, 20, 30, 40, 46, 52, 58, 64, 70, 78, 86], [9, 11, 14, 17, 21, 26, 32, 38, 48, 60, 76, 90]))
def door_con():
    n = 229; k = np.arange(n); from scipy.ndimage import gaussian_filter1d as g; th = g(TH(k), 2.5); ex, ez = torch.tensor(-.005 - .7 * np.sin(th), dtype=torch.float32), torch.tensor(.115 + .7 * np.cos(th), dtype=torch.float32)
    wl = torch.tensor(np.interp(k, [16, 24, 62, 68], [0, 1, 1, 0]), dtype=torch.float32); wr = torch.tensor(np.interp(k, [0, 12, 20], [1, 1, 0]), dtype=torch.float32)
    wq = torch.tensor(np.interp(k, [22, 30, 228], [0, 1, 1]), dtype=torch.float32); wp = torch.tensor(np.interp(k, [66, 74, 228], [0, 1, 1]), dtype=torch.float32)
    def f(X, q, b):
        L = 0.
        for w, j in ((wl, 13), (wr, 14)): L = L + (w * ((X[:, j, 0] - ex + .03) ** 2 + (X[:, j, 2] - ez - .03) ** 2 + (X[:, j, 1] + .36).abs().sub(.27).clamp(min=0) ** 2)).mean() * 120
        c, s_ = torch.cos(-b[:, 2] - q[:, 2]), torch.sin(-b[:, 2] - q[:, 2]); hip = (X[:, 11] + X[:, 12]) / 2
        for j, el, w, sg in ((14, 8, wq, -1.), (13, 7, wp, 1.)):                       # hands stay before the body, not through it and not far out
            d = X[:, j] - hip; fw = d[:, 0] * c - d[:, 1] * s_; la = (d[:, 0] * s_ + d[:, 1] * c) * sg; L = L + (w * ((.27 - fw).clamp(min=0) ** 2 + (fw - .42).clamp(min=0) ** 2 + (-.02 - la).clamp(min=0) ** 2 + (la - .28).clamp(min=0) ** 2)).mean() * 80
        return L
    return f, th
def bowl_con():
    n = 128; k = np.arange(n); w = torch.tensor(np.interp(k, [0, 15, 25, 127], [.3, .5, 1, 1]), dtype=torch.float32)
    def f(X, q, b):
        d = X[:, 13] - X[:, 14]; c, s = torch.cos(-b[:, 2] - q[:, 2]), torch.sin(-b[:, 2] - q[:, 2]); fw = d[:, 0] * c - d[:, 1] * s; la = d[:, 0] * s + d[:, 1] * c
        m = (X[:, 13] + X[:, 14]) / 2; w0 = torch.tensor(np.interp(k, [0, 6, 16], [1, 1, 0]), dtype=torch.float32)
        return (w * (((fw - .03) ** 2) + (la - .17) ** 2)).mean() * 60 + (w0 * ((m[:, 0] - .17) ** 2 + (m[:, 1] + .15) ** 2)).mean() * 60 + ((b[:, 0] + .24).clamp(min=0) ** 2).mean() * 60
    return f
def pass_con():                                                                   # the glass changes hands while the front robot hides it
    n = 153; k = np.arange(n); w = torch.tensor(np.exp(-((k - 109) / 5.) ** 2), dtype=torch.float32)
    w2 = torch.tensor(np.interp(k, [36, 48, 70, 80], [0, 1, 1, 0]), dtype=torch.float32); w3 = torch.tensor(np.interp(k, [48, 56, 71, 76], [0, 1, 1, 0]), dtype=torch.float32)
    return lambda X, q, b: (w3 * ((X[:, 13, :2] - X[:, 9, :2]) ** 2).sum(1)).mean() * 250 + (w * (((X[:, 13] - X[:, 14]).norm(dim=-1) - .13) ** 2)).mean() * 150 + (w2 * (X[:, 13, 1] + .47) ** 2).mean() * 60
def ray(shot, sl, k, px, dist):
    """place on the line of sight through a pixel, at a distance along the camera's axis, in the bench's frame"""
    R, c, f, k1 = cam(shot, [k]); R, c = R[0].numpy(), c[0].numpy(); u = (np.array(px, float) - [960, 540]) / f; v = u.copy()
    for _ in range(8): v = u / (1 + k1 * (v @ v))
    return (R.T @ np.r_[v, 1.]) * dist + c - np.r_[slot(*map(int, sl.split(','))), 0]
def depth(shot, sl, k, P): R, c, f, k1 = cam(shot, [k]); return float((R[0].numpy() @ (np.asarray(P) + np.r_[slot(*map(int, sl.split(','))), 0] - c[0].numpy()))[2])
def camdir(shot, k, v): R = cam(shot, [k])[0][0].numpy(); v = R.T @ np.array(v, float); return v / np.linalg.norm(v)
def upto(z, side=None):                                                           # an orientation whose own upright axis is z
    x = np.cross([0., 1., 0.] if side is None else side, z); x /= np.linalg.norm(x); return Ro.from_matrix(np.stack([x, np.cross(z, x), z], 1))
def spl(K, V, n):
    from scipy.interpolate import PchipInterpolator as P; from scipy.ndimage import gaussian_filter1d as g; return g(P(K, np.array(V), extrapolate=True)(np.clip(np.arange(n), K[0], K[-1])), 1.5, axis=0, mode='nearest')
def pose7(p, R): return np.concatenate([p, R.as_quat()[:, [3, 0, 1, 2]]], 1)
pad = lambda A: np.concatenate([A[:1], A, A[-1:]]).astype(np.float32)
def save(name, E):
    np.savez_compressed(f'WORK/dir/rec/actors_{name}.npz', meta=json.dumps([dict(kind=e['kind'], slot=e['slot'], links=e['L'], mirror=False, scale=K_, things=list(e.get('things', {}))) for e in E]), **{f'x{i}': e['X'] for i, e in enumerate(E)}, **{f'x{i}_{t}': v for i, e in enumerate(E) for t, v in e.get('things', {}).items()}); print('saved', name)
def load(a): return pickle.load(open(f'WORK/dir/h_{a}.pkl', 'rb'))
if __name__ == '__main__':
    if 'fit' in sys.argv: f, th = door_con(); r = hfit.go('D', con=f); hfit.show(r, [0, 10, 20, 35, 50, 60, 75, 90, 100, 124, 154, 190], 'WORK/dir/hs_D.jpg'); r = hfit.go('F', con=bowl_con()); hfit.show(r, [0, 20, 40, 60, 80, 100], 'WORK/dir/hs_F.jpg'); r = hfit.go('G', con=pass_con()); hfit.show(r, [0, 62, 84, 96, 110, 130], 'WORK/dir/hs_G.jpg'); hfit.go('G2')
    # D: the dishwasher door
    f, th = door_con(); r = load('D'); n = 229; ks = np.arange(n); e = np.c_[-.005 - .7 * np.sin(th), np.full(n, -.36), .115 + .7 * np.cos(th)]
    for j, s in ((13, 'left'), (14, 'right')): print(s, 'hand to door edge (forward, along, up) cm', [(int(k), (100 * (r['X'][k, j] - e[k])).round(0).tolist()) for k in (0, 10, 20, 30, 40, 50, 60)])
    fl = shapes([(0, RELAX), (12, RELAX), (24, EDGE), (58, EDGE), (72, RELAX), (100, FLAT), (228, RELAX)], n); fr = shapes([(0, EDGE), (14, EDGE), (24, FLAT), (60, FLAT), (80, RELAX), (228, RELAX)], n)
    X, L, Q = full_body(r['q'], r['base'], fr, fl); dr = pose7(np.repeat([[-.005, -.36, .115]], n, 0), Ro.from_rotvec(np.c_[0 * th, -th, 0 * th])); save('D', [dict(kind='door', slot='2,14', X=X, L=L, things=dict(door=pad(dr)))])
    # F: the bowl
    r = load('F'); n = 128; Kb = sorted(H.BOWL); P = []; Z = []
    bot = {0: None, 20: (.72, .42, -.55), 40: (.35, .35, -.87), 60: (.22, .25, -.94), 80: (.17, .25, -.95), 100: (.11, .20, -.97), 124: (.05, .42, -.90)}
    for k in Kb: g = (r['X'][k, 13] + r['X'][k, 14]) / 2; p = ray('F', '5,8', k, H.BOWL[k], depth('F', '5,8', k, g)); P.append(p); Z.append([0, 0, 1.] if bot[k] is None else -camdir('F', k, bot[k])); print('bowl', k, p.round(2), 'left hand', (100 * (r['X'][k, 13] - p)).round(0), 'right', (100 * (r['X'][k, 14] - p)).round(0))
    p, z = spl(Kb, P, n), spl(Kb, Z, n); z /= np.linalg.norm(z, axis=1, keepdims=True); R = Ro.concatenate([upto(z_) for z_ in z]); p = p - .036 * z
    X, L, Q = full_body(r['q'], r['base'], shapes([(0, SOFT)], n), shapes([(0, SOFT), (20, CUPP), (127, CUPP)], n)); save('F', [dict(kind='bowl', slot='5,8', X=X, L=L, things=dict(bowl=pad(pose7(p, R))))])
    # G: the glass goes from the plate into the left hand, then into the right
    r = load('G'); n = 153; T0 = 66; g = r['X'][T0, 13]; rest = np.array([g[0] + .0, g[1] + .0, .914 + .048]); print('glass hand at pick', g.round(2)); Kg = {74: (1000, 700, 13), 84: (953, 616, 13), 96: (740, 587, 13), 110: (640, 640, None), 130: (633, 746, 14), 150: (608, 746, 14)}; ax = {74: (-.3, -.95, 0), 84: (-.6, -.75, -.2), 96: (-.97, -.15, -.2), 110: (-.8, .3, -.4), 130: (.72, .69, -.1), 150: (.72, .69, -.1)}
    KK = [0, T0] + list(Kg); P = [rest, rest]; Z = [[0, 0, 1.]] * 2
    for k, (u, v, h) in Kg.items(): q_ = r['X'][k, h] if h else (r['X'][k, 13] + r['X'][k, 14]) / 2; p = ray('G', '18,12', k, (u, v), depth('G', '18,12', k, q_)); P.append(p); Z.append(camdir('G', k, ax[k])); print('glass', k, p.round(2), 'left', (100 * (r['X'][k, 13] - p)).round(0), 'right', (100 * (r['X'][k, 14] - p)).round(0))
    p, z = spl(KK, P, n), spl(KK, Z, n); z /= np.linalg.norm(z, axis=1, keepdims=True); p = p - .048 * z; thg = pad(pose7(p, Ro.concatenate([upto(z_) for z_ in z])))
    X, L, Q = full_body(r['q'], r['base'], shapes([(0, RELAX), (100, RELAX), (112, GRIP), (152, GRIP)], n), shapes([(0, HOLD), (30, RELAX), (52, FLAT), (64, HOLD), (70, GRIP), (108, GRIP), (118, RELAX)], n)); E = [dict(kind='cup', slot='18,12', X=X, L=L, things=dict(glass=thg))]
    r = load('G2'); X, L, Q = full_body(r['q'], r['base'], shapes([(0, RELAX)], n), shapes([(0, RELAX), (80, HOLD), (110, RELAX)], n)); E.append(dict(kind='cup', slot='18,13', X=X, L=L)); save('G', E)
