"""python rest_on.py : shot D. hands lie on the door as drawn (slab and handle): no finger inside, finger ends on the top edge while the film's hand is there; arms solved for the wrists that this needs"""
from hold import *
from scipy.ndimage import gaussian_filter1d as gf
BC, BH = np.array([-.012, 0, .375]), np.array([.015, .296, .36]); HB = (np.array([-.067, 0, .645]), .009, .2)
FREE = 62
def to_door(P, th): return Ro.from_rotvec([0, -th, 0]).inv().apply(P - np.array([-.005, -.36, .115]))
def sdist(P, th):
    q = to_door(P, th); fx, tz = (BC[0] - BH[0] - q[:, 0]) if th < np.radians(56) else (q[:, 0] - BC[0] - BH[0]), q[:, 2] - BC[2] - BH[2]; fx = fx if not np.radians(52) < th < np.radians(66) else np.full(len(q), -9.); b = np.where((fx > 0) & (tz > 0), np.hypot(np.maximum(fx, 0), np.maximum(tz, 0)), np.maximum(fx, tz)); b = np.where((fx > 0) & (tz > 0), np.maximum(b, 0), b); y = np.clip(q[:, 1], -HB[2], HB[2]); h = np.linalg.norm(q - np.stack([np.full(len(q), HB[0][0]), y, np.full(len(q), HB[0][2])], 1), axis=1) - HB[1]; return np.minimum(b, h), q
PALM = np.array([[x, y, z] for x in (-.030, .012) for y in (-.032, 0, .032) for z in (-.04, -.07, -.10)])
def pts_of(f, w, s): m = PALM * ([1, -1, 1] if s == 'l' else 1); return np.r_[world(f, w, s), (w[0] + w[1].apply(m)) * K_]
def mk(g): q = np.zeros(16); q[:4] = g[:4]; q[5::3] = g[4] + g[5] * np.linspace(-1, 1, 4); q[6::3] = g[6] + g[7] * np.linspace(-1, 1, 4); q[4::3] = g[8] * np.array([-1.2, -.3, .5, 1.3]); return q
G0 = np.array([1.2, .45, .15, .2, .30, .02, .30, .02, .03]); GL, GH = np.array([.72, .36, .02, .02, .03, -.15, .03, -.15, 0]), np.array([1.93, 1.2, 1.2, 1.2, 1.2, .15, 1.2, .15, .07])
def step(w, s, th, wt, x0, y0):
    def un(v): return (w[0] + v[:3], Ro.from_rotvec(v[3:6]) * w[1]), mk(v[6:])
    def f(v):
        ww, q = un(v); P = pts_of(q, ww, s); d, qd = sdist(P, th); g = d - np.r_[np.full(25, R_F), np.full(len(PALM), .002)] * K_; tip = np.array([9, 14, 19, 24]); top = qd[tip] - [BC[0], 0, BC[2] + BH[2]]; e = [120 * np.minimum(g - .006, 0), wt * 9 * g[tip], wt * 3 * np.maximum(np.abs(top[:, 0]) - .025, 0), wt * 4 * np.maximum(np.abs(top[:, 2]) - .02, 0), wt * 4 * np.maximum(np.abs(qd[tip, 1]) - .27, 0)]
        return np.r_[np.concatenate(e), 2.2 * v[:3], .30 * v[3:6], .05 * (v[6:] - G0), .5 * (v[:3] - x0[:3]), .10 * (v[3:6] - x0[3:6]), .03 * (v[6:] - x0[6:])]
    r = least_squares(f, x0, bounds=(np.r_[[-.15] * 3, [-.9] * 3, GL], np.r_[[.15] * 3, [.9] * 3, GH]), max_nfev=80); ww, q = un(r.x); d, _ = sdist(pts_of(q, ww, s), th); return r.x, ww, q, (d - np.r_[np.full(25, R_F), np.full(len(PALM), .002)] * K_)
def arm(q0, b, k, ww, s, y0):
    M3 = np.diag([1., -1, 1]); Q = ww[1].as_matrix() @ np.diag([-1., 1, -1]); hl = (q0[k, 0], q0[k, 1])
    if s == 'l': x, e, a = ik((M3 @ ww[0], M3 @ Q @ M3), (b[k, 0], -b[k, 1], -b[k, 2]), hl, y0, n=1, wy=-q0[k, 2]); return x, x[2:] * SG, e, a
    x, e, a = ik((ww[0], Q), tuple(b[k]), hl, y0, n=1, wy=q0[k, 2]); return x, x[2:], e, a
if __name__ == '__main__':
    r = load('D'); n = 229; f_, th = door_con(); q = r['q'].copy(); b = r['base'].copy(); b[:, :2] /= K_; fr = shapes([(0, EDGE), (14, EDGE), (24, FLAT), (60, FLAT), (80, RELAX), (228, RELAX)], n); fl = shapes([(0, RELAX), (12, RELAX), (24, EDGE), (58, EDGE), (72, RELAX), (100, FLAT), (228, RELAX)], n); X, L, Q = full_body(q, r['base'], fr, fl, report=False)
    W = dict(r=np.interp(np.arange(n), [0, 11, 20], [1, 1, 0]), l=np.interp(np.arange(n), [12, 22, 60, 68], [0, 1, 1, 0])); q2 = q.copy(); rng = dict(r=range(0, 58), l=range(0, 84)); H = dict(r=fr.copy(), l=fl.copy())
    for s, o in (('r', 12), ('l', 5)):
        x0 = np.r_[np.zeros(6), G0]; V = []
        for k in rng[s]: x0, ww, h, g = step(at(X, L, k, s), s, th[k], W[s][k], x0, None); V.append(x0)
        V = gf(np.array(V), 1.5, axis=0, mode='nearest'); m = len(V); u = np.clip((m - 1 - np.arange(m)) / 14., 0, 1)[:, None]; u = u * u * (3 - 2 * u); want = []
        for i, k in enumerate(rng[s]): w = at(X, L, k, s); want.append((w[0] + V[i, :3], Ro.from_rotvec(V[i, 3:6]) * w[1])); H[s][k] = mk(V[i, 6:])
        H[s][:m] = H[s][:m] * u + (fr if s == 'r' else fl)[:m] * (1 - u); off = np.zeros((m, 3))
        for turn in range(3):                                                     # the arm solver's trunk and the drawn trunk differ by a few cm: measured and taken out
            y0 = None; A, er = [], []
            for i, k in enumerate(rng[s]): y0 = np.r_[q[k, 0], q[k, 1], np.clip(q[k, o:o + 7] * (SG if s == 'l' else 1), LO + .04, HI - .04)] if y0 is None else y0; y0, a, e, an = arm(q, b, k, (want[i][0] - off[i], want[i][1]), s, y0); A.append(a); er.append((round(e), round(an)))
            q3 = q2.copy(); q3[:m, o:o + 7] = A; X3, _, _ = full_body(q3, r['base'], H['r'], H['l'], report=False); d_ = np.array([at(X3, L, k, s)[0] - want[i][0] for i, k in enumerate(rng[s])]); off += d_
        print(s, 'moved cm max', (100 * np.abs(V[:, :3]).max(0)).round(1), 'turn deg max', np.degrees(np.abs(V[:, 3:6]).max(0)).round(), 'arm error mm, deg', max(er), 'left over mm', (1000 * np.linalg.norm(d_, axis=1).max()).round(2)); A = np.array(A); q2[:m, o:o + 7] = A * u + q[:m, o:o + 7] * (1 - u)
    X, L, Q = full_body(q2, r['base'], H['r'], H['l'])
    for s in 'rl':
        g = [(lambda d: (d - np.r_[np.full(25, R_F), np.full(len(PALM), .002)] * K_) * 1000)(sdist(pts_of(H[s][k], at(X, L, k, s), s), th[k])[0]) for k in range(0, 96)]; print(s, 'nearest mm every 4th picture', [round(float(x.min()), 1) for x in g[::4]], 'worst', round(float(min(x.min() for x in g)), 1), 'at', int(np.argmin([x.min() for x in g])), 'finger ends mm', [np.round(x[[9, 14, 19, 24]]).astype(int).tolist() for x in g[:72:10]])
    dr = pose7(np.repeat([[-.005, -.36, .115]], n, 0), Ro.from_rotvec(np.c_[0 * th, -th, 0 * th])); save('D', [dict(kind='door', slot='2,14', X=X, L=L, things=dict(door=pad(dr)))])
