"""KF=1.13 python pinch.py : shot F. the bowl goes where the film shows it, the left hand is put on its rim (thumb outside, fingers behind the rim) and the arm is solved for that"""
from hold import *
from actors2 import full
def thumb_on_wall():
    """thumb angles that touch the bowl's outside when the fingers lie behind the rim; hand in the bowl's frame"""
    x_ = np.array([0, 0, 1.]); d = np.array([1., 0, 0]); zh = -d; yh = np.cross(zh, x_); Rh = Ro.from_matrix(np.stack([x_, yh, zh], 1))
    def f(v, full=False):
        q = np.zeros(16); q[:4] = v[:4]; q[5::3] = v[4]; q[6::3] = v[5]; P = hand_pts(q, 'l'); w = np.array([-v[6], v[7], v[8]]); W_ = (w + Rh.apply(P * K_)); g = dist(W_, np.zeros(3), Ro.identity()).reshape(5, 5) - R_F * K_
        if full: return q, w, Rh, g
        return np.r_[80 * np.minimum(g, 0).ravel(), 14 * g[0, 4], 10 * g[0, 3], 10 * (W_.reshape(5, 5, 3)[1:, 2:, 2] - .070 - R_F * K_).ravel(), 2 * (v[6] - .235), 2 * v[7], .05 * (v[:6] - [1.5, .6, .3, .3, .12, .12])]
    s = min((least_squares(f, np.r_[t, .4, .2, .3, .1, .12, .235, 0., .09], bounds=([.72, .36, .02, .02, .02, .02, .20, -.05, .05], [1.9, 1.2, 1.35, 1.4, .5, .6, .27, .05, .14])) for t in (.9, 1.3, 1.7)), key=lambda s: s.cost); q, w, Rh, g = f(s.x, True); print('rim grip: thumb gap mm', (1000 * g[0, 3:]).round(1), 'finger ends', (1000 * g[1:, 4]).round(1), 'nearest', round(1000 * g.min(), 1), 'wrist in bowl frame', w.round(3)); return q, w, Rh
def carry(r, X, L, n, slot_, pxk, botk, rest, t0, t1, shape0, dep, seedrow=None, off=None):
    q0 = r['q'].copy(); b0 = r['base'].copy(); b = b0.copy(); b[:, :2] /= K_; gq, gw, gR = GRIP_; z = spl(list(botk), [np.array([0, 0, 1.]) if v is None else -camdir('F', k, v) for k, v in botk.items()], n); z /= np.linalg.norm(z, axis=1, keepdims=True); kk = sorted(pxk); px = spl(kk, [pxk[k] for k in kk], n); C, Rb, W_ = [], [], []
    for k in range(n):
        h = X[k + 1, L.index('left_wrist_side'), :3] * K_; ir = camdir('F', k, (1, dep[1], 0)); d = ir - (ir @ z[k]) * z[k]; d /= np.linalg.norm(d); R = Ro.from_matrix(np.stack([d, np.cross(z[k], d), z[k]], 1)); u = np.clip((k - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); p = ray('F', slot_, k, px[k], depth('F', slot_, k, h) + dep[0]) - .036 * z[k]; C.append(rest * (1 - u) + p * u); Rb.append(R)
    C = np.array(C); C[:, :] = np.where((np.arange(n) <= t0)[:, None], rest, C); from scipy.ndimage import gaussian_filter1d as gf; C[t0 + 1:] = gf(C, 2., axis=0)[t0 + 1:]; er = []; x = None; A = q0[:, 5:12].copy(); M3 = np.diag([1., -1, 1])
    for k in range(n):
        w = C[k] + Rb[k].apply(gw); Q = (Rb[k] * gR).as_matrix() @ np.diag([-1., 1, -1]); p = w / K_ - (0 if off is None else off[k]); bm = (b[k, 0], -b[k, 1], -b[k, 2]); y0 = np.r_[q0[k, 0], q0[k, 1], np.clip(q0[k, 5:12] * SG, LO + .04, HI - .04)] if x is None else x; x, e, a = ik((M3 @ p, M3 @ Q @ M3), bm, (min(q0[k, 0], .83), q0[k, 1]), y0, n=5 if k == 0 else 1, wy=-q0[k, 2]); A[k] = x[2:] * SG; er.append((round(e), round(a)))
    q = q0.copy(); q[:, 5:12] = A; return q, C, Rb, er
from scipy.ndimage import gaussian_filter1d as gf
def exact(o, r, n, a):
    """solves again with the difference between wanted and drawn wrist taken out"""
    off = np.zeros((n, 3)); gq, gw, gR = GRIP_
    for _ in range(5):
        q, C, Rb, er = o; X3, L3, _ = full_body(q, r['base'], shapes([(0, SOFT)], n), shapes([(0, CUPP)], n), report=False); W3 = [at(X3, L3, k, 'l') for k in range(n)]; d = np.array([(w[0] * K_ - (w[1] * gR.inv()).apply(gw + 0 * gw) - C[k] + (w[1] * gR.inv()).apply([0, 0, .036]) - Rb[k].apply([0, 0, .036])) / K_ for k, w in enumerate(W3)]); d = gf(d, 1.5, axis=0, mode='nearest'); off += d; o = carry(*a[:-1], a[-1], off=off)
    print('   wrist left over mm', (1000 * np.linalg.norm(d, axis=1)[[0, 30, 60, 75, 90, 120]]).round(1), 'arm error', np.array(o[3]).max(0)); return o
def place_like(R, q, sl):
    """stand (x, y, turn) at a bench so that the shoulders are where the film has them"""
    from fit import pts, proj; ks = np.array(R['ks']); ok = (R['K'][:, 5:7, 2] > .5).all(1); ks_, tg = ks[ok][::3], R['K'][ok][::3, 5:7, :2]; o = torch.tensor([*slot(*map(int, sl.split(','))), 0.], dtype=torch.float32); FT.SC, FT.SH, FT.SZ, FT.DZ = K_, .18, .298, 0.; b0 = R['base'].mean(0)
    def f(v): p, z = proj(pts(torch.tensor(q[ks_], dtype=torch.float32), torch.tensor(np.repeat(np.r_[v, b0[2]][None], len(ks_), 0), dtype=torch.float32)) + o, cam('F', list(ks_))); return np.r_[((p[:, 5:7].numpy() - tg) * [1, .3]).ravel() / 100, (v[0] + .42) * 4]
    s = least_squares(f, b0[:2].astype(float), diff_step=3e-3); print('   shoulders off px', np.abs(f(s.x)[:-1]).reshape(-1, 2).mean(0).round(2) * [100, 330]); return np.r_[s.x, b0[2]]
def attach(X, L, C, Rb, t0, t1):
    """from the lift on the bowl is fixed to the hand as it really is"""
    gq, gw, gR = GRIP_; C2, R2 = [], []
    for k in range(len(C)):
        w, Rw = at(X, L, k, 'l'); Rh = Rw * gR.inv(); ch = w * K_ - Rh.apply(gw); u = np.clip((k - t0) / (t1 - t0), 0, 1); u = u * u * (3 - 2 * u); C2.append(C[k] * (1 - u) + ch * u); R2.append(Rb[k] * Ro.from_rotvec((Rb[k].inv() * Rh).as_rotvec() * u))
    return np.array(C2), R2
if __name__ == '__main__':
    GRIP_ = thumb_on_wall(); n = 128; E = []; plate = np.array([.285, -.172, .918])
    r = load('F'); X, L, Q = full_body(r['q'], r['base'], shapes([(0, SOFT)], n), shapes([(0, CUPP)], n), report=False); bot = {0: None, 7: None, 20: (.72, .42, -.55), 40: (.35, .35, -.87), 60: (.22, .25, -.94), 80: (.17, .25, -.95), 100: (.11, .20, -.97), 124: (.05, .20, -.97), 127: (.05, .18, -.97)}
    best = None
    for de in (-.10, -.05, 0., .05):
        for ti in (-.5, -.25, 0., .25, .5):
            o = carry(r, X, L, n, '4,8', H.BOWL, bot, plate, 6, 14, None, (de, ti)); er = np.array(o[3]); sp = np.abs(np.diff(o[0][:, 5:12], axis=0)).max() * FR; c = er[:, 0].max() + er[:, 1].max() * .7 + 2.5 * max(sp - 3, 0)
            if best is None or c < best[0]: best = (c, de, ti, er.max(0), sp, o)
    print('best depth, tilt', best[1:5]); q, C, Rb, er = exact(best[5], r, n, (r, X, L, n, '4,8', H.BOWL, bot, plate, 6, 14, None, best[1:3])); from scipy.ndimage import gaussian_filter1d as gf; q[:, 5:12] = gf(q[:, 5:12], 1.2, axis=0, mode='nearest'); g = np.repeat(GRIP_[0][None], n, 0); X, L, Q = full_body(q, r['base'], shapes([(0, SOFT)], n), g)
    C, Rb = attach(X, L, C, Rb, 4, 9)
    from fit import proj
    print('jump at the lift mm, first robot', (1000 * np.linalg.norm(np.diff(C, axis=0), axis=1))[:14].round(0))
    print('film minus ours, bowl px', [(np.array(H.BOWL[k]) - proj(torch.tensor([[C[k] + Rb[k].apply([0, 0, .036])]], dtype=torch.float32) + torch.tensor([*slot(4, 8), 0.], dtype=torch.float32), cam('F', [k]))[0][0, 0].numpy()).round().tolist() for k in H.BOWL]); print('thumb gap mm', [(1000 * (dist(world(g[k], at(X, L, k, 'l'), 'l'), C[k], Rb[k]) - R_F * K_)).min().round(1) for k in range(0, 128, 9)])
    E.append(dict(kind='bowl', slot='4,8', X=X, L=L, things=dict(bowl=pad(pose7(C, Ro.concatenate(Rb))))))
    # the second robot: turned from its own film fit, one bench nearer than before, stand moved until its shoulders lie where the film has them
    R2 = [q_ for q_ in pickle.load(open('WORK/pose/fit_F.pkl', 'rb')) if q_['slot'] == '6,8'][0]; q2 = full(R2, n).astype(float); q2[:, 0] = np.clip(q2[:, 0] + .13, .7, .82); bs = place_like(R2, q2, '5,8'); print('second robot stands at', bs.round(2)); r2 = dict(q=q2, base=np.repeat(bs[None], n, 0)); X2, L2, _ = full_body(q2, r2['base'], shapes([(0, SOFT)], n), shapes([(0, CUPP)], n), report=False)
    px2 = {0: (1240, 745), 66: (1240, 745), 73: (1215, 700), 80: (1160, 660), 90: (1100, 612), 100: (1020, 640), 110: (940, 688), 120: (852, 732), 127: (785, 765)}; bt2 = {0: None, 68: None, 80: (.5, .4, -.75), 90: (.15, .15, -.97), 100: (.1, .2, -.97), 110: (.1, .2, -.97), 120: (.05, .2, -.97), 127: (.05, .2, -.97)}; best = None
    for de in (-.10, -.03, .04):
        for ti in (-.5, -.2, .1, .4):
            o = carry(r2, X2, L2, n, '5,8', px2, bt2, np.array([.17, -.19, .934]), 68, 77, None, (de, ti)); er = np.array(o[3])[50:]; c = er[:, 0].max() + er[:, 1].max() * .7
            if best is None or c < best[0]: best = (c, de, ti, er.max(0), o)
    print('second robot', best[1:4]); q3, C3, R3, _ = exact(best[4], r2, n, (r2, X2, L2, n, '5,8', px2, bt2, np.array([.17, -.19, .934]), 68, 77, None, best[1:3])); w = np.clip((np.arange(n) - 36) / 22., 0, 1)[:, None]; w = w * w * (3 - 2 * w); q3[:, 5:12] = gf(q2[:, 5:12] * (1 - w) + q3[:, 5:12] * w, 1.5, axis=0, mode='nearest'); X2, L2, _ = full_body(q3, r2['base'], shapes([(0, SOFT)], n), shapes([(0, CUPP), (50, CUPP), (64, GRIP_[0]), (127, GRIP_[0])], n)); C3b = C3.copy(); C3, R3 = attach(X2, L2, C3, R3, 66, 71); print('second robot: hand to bowl difference mm', (1000 * np.linalg.norm(C3 - C3b, axis=1))[60:84:3].round(0)); E.append(dict(kind='bowl', slot='5,8', X=X2, L=L2, things=dict(bowl=pad(pose7(C3, Ro.concatenate(R3)))))); save('F', E)
