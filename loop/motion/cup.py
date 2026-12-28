from director import *
import itertools
Z = {j: np.load(JOBS[j]['lib'])['plans'].astype(float) for j in ('cup', 'plate')}
def rows(job, pi, base, target=None, lift=96, path=(), n=None):
    """a pick from the library turned to stand at base (x, y, yaw), followed by a path of the thing (robot frame: forward, left, height, seconds, height of pelvis, lean, turn of the hand about the vertical, tilt)"""
    P = Z[job][pi]; Y = RY(base[2]); o = np.array([cp.PX, cp.PY, 0]); b = np.array([base[0], base[1], 0]); W = lambda v: (Y @ (np.asarray(v) - o).T).T + b; A = P[:lift + 1].copy(); n0 = len(P) - 11
    A[:, 27:30] = W(A[:, 27:30]); A[:, 30:33] = (Y @ A[:, 30:33].T).T; A[:, :3] = W(A[:, :3]); last = P[lift]; x = None; bad = 0.
    from scipy.optimize import brentq
    h0 = last[2] - .162 * math.cos(last[3] / 2); q0 = np.r_[h0, last[3], last[4:11]]; p0, R0 = fk(h0, last[3], last[4:11]); rel = R0.T @ (last[27:30] - p0); axr = R0.T @ last[30:33]; K = [(0., q0)]; TWK = [(0., 0.)]; t = 0.
    for f, l, z, dt, h, ln, spin, tilt, *tw_ in path:
        t += dt; TWK.append((t, tw_[0] if tw_ else 0.)); Q = Ro.from_euler('z', spin).as_matrix() @ R0 @ Ro.from_rotvec([0, 0, 0]).as_matrix(); Q = Ro.from_rotvec(np.array([-math.sin(0), 1, 0]) * tilt).as_matrix() @ Q; tgt = np.array([f + cp.PX, l + cp.PY, z]); pose = (tgt - Q @ rel, Q); y, e, a = ik(pose, (cp.PX, cp.PY, 0.), (h, ln), K[-1][1], n=5, seed=1); bad = max(bad, e + a * .3); K.append((t, y))
    B = []
    for s in np.arange(PDT, t + .001, PDT): v = keys(K, s); p, Q = fk(v[0], v[1], v[2:]); tb = torso(v[0], v[1])[0]; y_ = float(keys(TWK, s)); Y2 = RY(base[2] + y_); W2 = lambda v: Y2 @ (np.asarray(v) - o) + b; B.append(np.r_[W2(tb), v[1], v[2:], P[lift, 11:27], W2(p + Q @ rel), Y2 @ (Q @ axr)])
    rows.tw = [(lift * PDT + t_, w_) for t_, w_ in TWK]; A = np.r_[A, B] if B else A; return np.r_[A, np.repeat(A[-1:], 12, 0)], bad, n0
def body_of(P, t0): return [(t0 + i * PDT, (P[i, 2] - .162 * math.cos(P[i, 3] / 2), P[i, 3])) for i in range(0, len(P), 3)]
def nearest(job, f, l, k=6): d = np.hypot(Z[job][:, 0, 27] - cp.PX - f, Z[job][:, 0, 28] - cp.PY - l); return np.argsort(d)[:k]
PATH = [(.42, -.12, 1.12, .55, .775, .05, .3, 0.), (.40, .0, 1.10, .5, .775, .05, .6, 0.), (.36, .10, .90, .8, .765, .12, .8, 0.), (.36, .12, .84, 1.6, .76, .15, .8, 0.)]
def g_trial(a):
    global _g
    if '_g' not in globals(): _g = model(mirror=True, rack=False)
    base, pi, t0, seed, T = a['base'], a['pi'], a['t0'], a['seed'], a.get('T', 6.4); P, bad, n0 = rows('cup', pi, base, path=PATH); m = _g
    hang = BodyRobot().hang; R1 = [(-3., hang[1]), (-1.5, np.array([-.55, -.35, .1, -1.5, 0, 0, 0])), (max(t0 - .9, -1.), np.array([-.75, -.40, .1, -1.25, 0, 0, 0])), (t0 - .1, P[0, 4:11])]; L1 = [(-3, hang[0]), (-1.5, np.array([.12, .30, 0, -.85, 0, 0, 0])), (3.6, np.array([.05, .28, 0, -.95, 0, 0, 0])), (4.6, np.array([-.35, .22, .1, -1.35, .2, 0, 0]))]
    body = [(-3., (.775, 0.)), (t0 - 1., (.772, .06))] + body_of(P, t0); p, i = run(m, T, base, body, R1, L1, [(-3, P[0, 11:27])], pick=dict(P=P, t0=t0, i0=0, n=n0), seed=seed, rough=.4); cq = i['cq']
    if not len(p): return dict(a=a, ok=False)
    z = p[:, cq + 2]; end = P[-1, 27:30]; e_ = np.linalg.norm(p[-1, cq:cq + 3] - end); ok = i['up'] and e_ < (.09 if t0 < 2.4 else .3) and z[-1] > .86; return dict(a=a, bad=round(bad), ok=bool(ok), up=i['up'], z=z[::40].round(2).tolist(), err=round(float(np.linalg.norm(p[-1, cq:cq + 3] - end)), 3), p=p if a.get('keep') else None)
if __name__ == '__main__':
    import multiprocessing as mp
    C = [dict(base=(bx, by, yw), pi=int(pi), t0=1.3, seed=0) for bx, by, yw in itertools.product((-.30, -.36), (-.15, -.22), (1.0, 1.25)) for pi in nearest('cup', *(RY(-yw) @ np.array([.14 - bx, .22 - by, 0]))[:2], 5)]
    with mp.Pool(2) as Q: R = Q.map(g_trial, C)
    print(len(C), 'held', sum(r['ok'] for r in R)); [print(r) for r in sorted(R, key=lambda r: r.get('err', 9))[:6]]
