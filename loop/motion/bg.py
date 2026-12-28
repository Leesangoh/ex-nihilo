"""python bg.py D|F|G|post : background robots of the film, simulated; the goals are corrected run by run (iterative learning) until the simulated joints follow the film's.
post: gives the crowd and shot C two hands with natural fingers"""
from kin import *
from actors2 import full, poses, head_smooth, NF
from mocap import tables
JN = ('shoulder_pitch', 'shoulder_roll', 'shoulder_yaw', 'elbow', 'wrist_yaw', 'wrist_pitch', 'wrist_side')
def free_model():
    m = model(rack=False)
    for g in range(m.ngeom):
        if m.geom_bodyid[g] == 0 and m.geom_type[g] != mujoco.mjtGeom.mjGEOM_PLANE: m.geom_contype[g] = 0; m.geom_conaffinity[g] = 0    # hands already keep clear of the counter in the fit
    return m
def fingers(n, seed):
    r = np.random.default_rng(seed); K = lambda: [(k, fing(r.uniform(.95, 1.5), r.uniform(.4, .65), r.uniform(.1, .35), r.uniform(.15, .45), r.uniform(.12, .5), r.uniform(.25, .65), r.uniform(.02, .08), r.uniform(.03, .08))) for k in np.arange(0, n + 80, 70)]; return shapes(K(), n), shapes(K(), n)
_H = {}
def with_hands(X, L, fr, fl):
    """replaces the right fingers and adds the left ones; X (n, links, 7)"""
    d = mujoco.MjData(M_); d.qpos[:] = M_.qpos0; W = M_.body('right_wrist_side').id; wr, wl = L.index('right_wrist_side'), L.index('left_wrist_side'); X = X.copy(); add = np.zeros((len(X), len(FL), 7), np.float32); ids = [M_.body(f).id for f in FL]
    for i in range(len(X)):
        for s, f in ((0, fr), (1, fl)):
            set_hand(d, f[min(max(i - 1, 0), len(f) - 1)]); mujoco.mj_kinematics(M_, d); Rw = d.xmat[W].reshape(3, 3); P = (d.xpos[ids] - d.xpos[W]) @ Rw; Q = Rw.T @ d.xmat[ids].reshape(-1, 3, 3); w = wl if s else wr
            if s: P = P @ My; Q = My @ Q @ My
            R = Ro.from_quat(X[i, w, 3:][[1, 2, 3, 0]]); A = np.c_[X[i, w, :3] + R.apply(P), (R * Ro.from_matrix(Q)).as_quat()[:, [3, 0, 1, 2]]]
            if s: add[i] = A
            else: X[i, [L.index(f_) for f_ in FL]] = A
    return np.concatenate([X, add], 1), L + ['lh_' + f for f in FL]
def one(a):
    global _m
    if '_m' not in globals(): _m = free_model()
    slot, q, base, seed = a; n = len(q); q = q.copy(); b = base.copy(); b[:2] /= K_; T = (n + 1) / FR; g = q.copy(); best = None; J = [(o + i, _m.jnt_qposadr[_m.joint(f'{s}_{j}').id]) for s, o in (('left', 5), ('right', 12)) for i, j in enumerate(JN)] + [(2, _m.jnt_qposadr[_m.joint('waist_yaw').id])]; er = []
    for it in range(4):
        tb = tables(np.arange(n), g); p, i = run(_m, T, tuple(b), tb['body'], tb['right'], tb['left'], [(-3, OPEN)], wy=tb['wy'], rough=.15, seed=seed)
        if not i['up'] or len(p) < n / FR / PDT - 3: break
        t = np.arange(n) / FR / PDT; S = np.stack([np.interp(t, np.arange(len(p)), p[:, a_]) for _, a_ in J], 1); e = q[:, [c for c, _ in J]] - S; m_ = float(np.degrees(np.abs(e[:, [0, 1, 2, 3, 7, 8, 9, 10, 14]]).mean())); er.append(round(m_, 2))
        if best is None or m_ < best[0]: best = (m_, p)
        from scipy.ndimage import gaussian_filter1d as gf
        lag = 3; e2 = np.concatenate([e[lag:], np.repeat(e[-1:], lag, 0)]); g[:, [c for c, _ in J]] += .7 * gf(e2, 1.5, axis=0)
    if best is None: return slot, None, None, None, er
    p = best[1]; X, L = poses(_m, p, n); ny, nd = head_smooth(q); ix = np.clip(np.arange(-1, n + 1), 0, n - 1); from actors2 import head as hd; X = hd(X, L, ny[ix], nd[ix]); fr, fl = fingers(n, seed); X, L = with_hands(X, L, fr, fl); return slot, X, L, np.abs(p[:, :2] - p[0, :2]).max(0).round(3).tolist(), er
if __name__ == '__main__':
    import multiprocessing as mp, time, json, mocap; w = sys.argv[1]; t = time.time(); mocap.smooth.__defaults__ = (2.0,); O = 'WORK/dir/rec/'
    if w == 'post':
        for f in ('film_lib', 'actors_C'):
            A = np.load(f'WORK/sync/v4/{f}.npz'); M = json.loads(str(A['meta'])); D = {}
            for i, me in enumerate(M): X = A[f'x{i}'].astype(np.float64); fr, fl = fingers(len(X), 100 + i); D[f'x{i}'], me['links'] = with_hands(X, me['links'], fr, fl); D[f'x{i}'] = D[f'x{i}'].astype(np.float32); me['scale'] = K_
            np.savez_compressed(O + f + '.npz', meta=json.dumps(M), **D); print(f, len(M), D['x0'].shape, round(time.time() - t))
        sys.exit()
    HERO = dict(D=('2,14',), G=('18,12', '18,13'), F=('5,8', '6,8'))[w]; F = pickle.load(open(f'WORK/pose/fit_{w}.pkl', 'rb')); Jb = [(R['slot'], full(R, NF[w]), R['base'].mean(0), i) for i, R in enumerate(F) if R['mm'] < 110 and R['slot'] not in HERO]
    if w == 'F':                                                                  # benches one row nearer than first thought; stands moved until the shoulders fit the film
        from pinch import place_like; J2 = []
        for (sl, q, b, i), Rr in zip(Jb, [R for R in F if R['mm'] < 110 and R['slot'] not in HERO]): r_, n_ = map(int, sl.split(',')); q = q.copy(); q[:, 0] = np.clip(q[:, 0] + .13, .66, .775); s2 = f'{r_ - 1},{n_}'; J2.append((s2, q, place_like(Rr, q, s2), i)); print(s2, J2[-1][2].round(2))
        Jb = J2
    with mp.get_context('fork').Pool(2) as P: R = P.map(one, Jb, chunksize=1)
    for r in R: print(r[0], 'FELL' if r[1] is None else 'ok drift', r[3], 'joint error deg by run', r[4])
    R = [r for r in R if r[1] is not None and max(r[3]) < .25]; np.savez_compressed(O + f'film_{w}.npz', meta=json.dumps([dict(kind='film', slot=r[0], links=r[2], mirror=False, scale=K_) for r in R]), **{f'x{i}': r[1].astype(np.float32) for i, r in enumerate(R)}); print(w, len(R), 'robots', round(time.time() - t))
