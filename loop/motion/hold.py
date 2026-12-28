"""KF=1.13 python hold.py F  |  python hold.py G : fingers and held things solved together, so that finger ends lie on the surface; then rec/actors_{F,G}.npz"""
from obj import *
from scipy.optimize import least_squares, minimize
_d = mujoco.MjData(M_); _d.qpos[:] = M_.qpos0; _W = M_.body('right_wrist_side').id; _B = {f: [M_.body(f'{f}{i}').id for i in (1, 2, 3)] for f in ('t', 'index', 'middle', 'ring', 'little')}
def hand_pts(f, side='r'):
    """per finger: middle joint, last joint, end, in the wrist's frame (robot units)"""
    set_hand(_d, f); mujoco.mj_kinematics(M_, _d); Rw = _d.xmat[_W].reshape(3, 3); O = []
    for n, b in _B.items():
        p = _d.xpos[b[1:]]; e = _d.xpos[b[2]] + _d.xmat[b[2]].reshape(3, 3) @ TIPR[n + '3']; m = (p[1] + p[0]) / 2; O += [p[0], m, p[1], (p[1] + e) / 2, e]
    O = (np.array(O) - _d.xpos[_W]) @ Rw; return O @ My if side == 'l' else O
R_F = .0085                                                                       # half a finger's thickness
def at(X, L, k, side): i = L.index(('left' if side == 'l' else 'right') + '_wrist_side'); return X[k + 1, i, :3].astype(float), Ro.from_quat(X[k + 1, i, 3:][[1, 2, 3, 0]])
def world(f, w, side): return (w[0] + w[1].apply(hand_pts(f, side))) * K_
FLO = np.array([.72, .36, .02, .02] + [-.16, .02, .05] * 4); FHI = np.array([1.93, 1.2, 1.35, 1.4] + [.16, 1.4, 1.5] * 4)
def glass_grip(r=.0405 / K_, h=.095 / K_):
    """one grip for a glass along the fingers: thumb on one side, fingers on the other. returns finger angles, middle of the rim in the wrist frame, axis from rim to base"""
    def f(v):
        P = hand_pts(v[:16]).reshape(5, 5, 3); c = np.array([v[16], v[17], 0]); a = np.array([v[18], v[19], -1.]); a /= np.linalg.norm(a); e = []
        for i in range(5):
            q = P[i, 2:] - c; s = q @ a; rad = np.linalg.norm(q - s[:, None] * a, axis=1); g = rad - r - R_F; e += list(60 * np.minimum(g, 0)); e.append(12 * g[2]); e.append(6 * g[0]); e += [15 * min(s[2] - v[20] - .012, 0), 15 * max(s[2] - v[20] - h + .015, 0)]
        q = P[:, :2].reshape(-1, 3) - c; s = q @ a; rad = np.linalg.norm(q - s[:, None] * a, axis=1); e += list(40 * np.minimum(rad - r - R_F, 0) * (s > v[20])); t = P[0, 4] - c; m = P[1:, 4].mean(0) - c; u = t[:2] / np.linalg.norm(t[:2]) + m[:2] / np.linalg.norm(m[:2]); return np.r_[e, .5 * u, .03 * (v[:16] - FLAT), .5 * v[18:20], 1.5 * (v[20] - .118)]
    b = min((least_squares(f, np.r_[np.clip(x0, FLO + .01, FHI - .01), -.055, .0, 0, 0, .118], bounds=(np.r_[FLO, -.09, -.03, -.5, -.5, .105], np.r_[FHI, -.03, .03, .5, .5, .15])) for x0 in (FLAT, RELAX, HOLD)), key=lambda s: s.cost); v = b.x; a = np.array([v[18], v[19], -1.]); a /= np.linalg.norm(a); c = np.array([v[16], v[17], 0]); P = hand_pts(v[:16]).reshape(5, 5, 3); g = [np.linalg.norm((p - c) - ((p - c) @ a) * a) - r - R_F for p in P[:, 4]]; print('glass grip, gap at finger ends mm', (1000 * np.array(g)).round(1), 'rim', v[16:21].round(3)); return v[:16], c + a * v[20], a, h
def bowl_step(wl, wr, p0, R, f0, wt):
    """one picture: shift of the bowl and both hands' fingers"""
    n = 11; idx = lambda v, o: np.r_[v[o:o + 4], np.repeat(0., 12)]
    def hands(v):
        A = []
        for o in (3, 14): g = v[o:o + 11]; q = np.zeros(16); q[:4] = g[:4]; q[5::3] = g[4] + g[5] * np.linspace(-1, 1, 4); q[6::3] = g[6] + g[7] * np.linspace(-1, 1, 4); q[4::3] = g[8] * np.array([-1.2, -.3, .5, 1.3]); A.append(q)
        return A
    def f(v):
        fl, fr = hands(v); e = []
        for q, w, s, k in ((fl, wl, 'l', wt[0]), (fr, wr, 'r', wt[1])):
            g = dist(world(q, w, s), p0 + v[:3], R) - R_F * K_; g = g.reshape(5, 5); e += list(80 * np.minimum(g, 0).ravel()); e += list(k * 12 * g[1:, 4]); e.append(k * 12 * g[0, 4]); e += list(k * 3 * g[1:, 2])
        return np.r_[e, 9 * v[:3] * [1, 1, 1], .12 * (v[3:] - f0)]
    s = least_squares(f, np.r_[0, 0, 0, f0], x_scale=np.r_[[.02] * 3, [.3] * 22], max_nfev=60); fl, fr = hands(s.x); ga = [(dist(world(q, w, sd), p0 + s.x[:3], R) - R_F * K_) for q, w, sd in ((fl, wl, 'l'), (fr, wr, 'r'))]; return s.x, np.clip(fl, FLO - .3, FHI), np.clip(fr, FLO - .3, FHI), ga
if __name__ == '__main__':
    from scipy.ndimage import gaussian_filter1d as gf
    if sys.argv[1] == 'F':
        r = load('F'); n = 128; X, L, Q = full_body(r['q'], r['base'], shapes([(0, SOFT)], n), shapes([(0, CUPP)], n)); Kb = sorted(H.BOWL); PL = np.array([.262, -.176, .918 + .036])
        bot = {0: None, 6: None, 20: (.72, .42, -.55), 40: (.35, .35, -.87), 60: (.22, .25, -.94), 80: (.17, .25, -.95), 100: (.11, .20, -.97), 124: (.05, .42, -.90)}; Zk = [np.array([0, 0, 1.]) if v is None else -camdir('F', k, v) for k, v in bot.items()]; z = spl(list(bot), Zk, n); z /= np.linalg.norm(z, axis=1, keepdims=True); px = spl(Kb, [H.BOWL[k] for k in Kb], n)
        ks = list(range(0, 127, 6)) + [127]; g0 = np.array([1.25, .4, .15, .2, .35, .0, .4, .0, .03, 0, 0]); f0 = np.r_[g0, g0]; S_, FL_, FR_ = [], [], []
        for k in ks:
            wl, wr = at(X, L, k, 'l'), at(X, L, k, 'r'); R = upto(z[k]); h = world(CUPP, wl, 'l').reshape(5, 5, 3)[1:, 4].mean(0); lift = min(1., max(0., (k - 6) / 8.)); p = ray('F', '4,8', k, px[k], depth('F', '4,8', k, h) + .02) if k > 8 else PL.copy(); c = p - .036 * z[k]
            v, fl, fr, ga = bowl_step(wl, wr, c, R, f0, (1., .35 if k > 20 else .7)); s = v[:3] if k > 8 else v[:3] * 0; f0 = v[3:] * .7 + f0 * .3; S_.append(c + s); FL_.append(fl); FR_.append(fr); print(k, 'bowl', (c + s).round(2), 'moved cm', (100 * s).round(1), 'gap mm left', (1000 * ga[0].reshape(5, 5)[:, 4]).round(), 'right', (1000 * ga[1].reshape(5, 5)[:, 4]).round())
        I = lambda V: spl(ks, V, n); p = I(S_); p[:7] = p[0]; X, L, Q = full_body(r['q'], r['base'], I(FR_), I(FL_)); save('F', [dict(kind='bowl', slot='4,8', X=X, L=L, things=dict(bowl=pad(pose7(p, Ro.concatenate([upto(z_) for z_ in z])))))])
    else:
        r = load('G'); n = 153; F_, rim, a, h = glass_grip(); OPEN_ = F_ * .35 + FLAT * .65; OPEN_[0] = 1.1; m1 = np.array([1, -1, 1.])
        fl = shapes([(0, HOLD), (30, RELAX), (48, OPEN_), (62, OPEN_), (67, F_), (108, F_), (116, RELAX)], n); fr = shapes([(0, RELAX), (96, RELAX), (103, OPEN_), (109, F_), (152, F_)], n); X, L, Q = full_body(r['q'], r['base'], fr, fl)
        def held(k, s): w = at(X, L, k, s); m = m1 if s == 'l' else np.ones(3); ax = w[1].apply(a * m); return (w[0] + w[1].apply(rim * m) + ax * h) * K_, -ax     # base and upright axis
        T0 = 67; P, Z = [], []; b0, z0 = held(T0, 'l'); rm = b0 + z0 * h * K_; rest = np.array([rm[0], rm[1], .9145]); print('rim held at', rm.round(3), 'rim of the standing glass', (rest + [0, 0, .095]).round(3)); print('at the pick the held base would be', b0.round(3), 'axis', z0.round(2), '-> rests at', rest.round(3))
        for k in range(n):
            pl, zl = held(k, 'l'); pr, zr = held(k, 'r'); u = np.clip((k - T0) / 5., 0, 1); u = u * u * (3 - 2 * u); w = np.clip((k - 105) / 8., 0, 1); w = w * w * (3 - 2 * w); q = pl * (1 - w) + pr * w; zz = zl * (1 - w) + zr * w; P.append(rest * (1 - u) + q * u); zz = np.array([0, 0, 1.]) * (1 - u) + zz * u; Z.append(zz / np.linalg.norm(zz))
        from fit import proj
        for k, t in ((84, (953, 616)), (96, (740, 587)), (130, (633, 746)), (150, (608, 746))): q, _ = proj(torch.tensor([[P[k] + .048 * Z[k]]], dtype=torch.float32) + torch.tensor([*slot(18, 12), 0.], dtype=torch.float32), cam('G', [k])); print(k, 'glass in the picture', q[0, 0].numpy().round(), 'film', t)
        E = [dict(kind='cup', slot='18,12', X=X, L=L, things=dict(glass=pad(pose7(np.array(P), Ro.concatenate([upto(z_) for z_ in Z])))))]
        r = load('G2'); X, L, Q = full_body(r['q'], r['base'], shapes([(0, RELAX)], n), shapes([(0, RELAX), (80, HOLD), (110, RELAX)], n)); E.append(dict(kind='cup', slot='18,13', X=X, L=L)); save('G', E)
