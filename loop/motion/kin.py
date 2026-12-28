"""film motion -> all joints of our robot: feet stay where they stand, legs solved for the pelvis, both hands with moving fingers.
Units: the robot at its own size; the kitchen is 1/1.09 of the film's, so pictures agree. Things (door, bowl, glass) are given in the film's units."""
import sys; sys.path[:0] = ['WORK/dir', 'WORK/pose']
from director import *
import pickle
K_ = float(os.environ.get('KF', 1.09)); FR = 24000 / 1001; My = np.diag([1., -1, 1])
RB = BodyRobot(); M_ = model(rack=False); J_ = lambda n: M_.jnt_qposadr[M_.joint(n).id]; V_ = lambda n: M_.jnt_dofadr[M_.joint(n).id]
FN = ['t_opp', 't_flex', 't_mcp', 't_ip'] + [f'{f}_{j}' for f in ('index', 'middle', 'ring', 'little') for j in ('abd', 'mcp', 'pip')]
LEG = ('hip_pitch', 'hip_roll', 'hip_yaw', 'knee', 'ankle_pitch', 'ankle_roll'); FL = ['hand'] + [f'{f}{i}' for f in ('t', 'index', 'middle', 'ring', 'little') for i in range(4)]; NAMES = [M_.body(i).name for i in range(1, M_.nbody)]
def fing(opp=1.2, tf=.5, tm=.25, ti=.3, mcp=.3, pip=.45, spread=.06, fan=.06):
    """a hand shape: thumb across, thumb bends, finger bends at the knuckle and in the middle (index to little a little more each), spread"""
    v = [opp, tf, tm, ti]
    for i, a in enumerate((-1.2, -.3, .5, 1.3)): v += [a * spread, mcp + fan * i, pip + fan * i]
    return np.array(v)
RELAX = fing(); FLAT = fing(1.5, .4, .1, .15, .10, .15, .09, .02); HOLD = fing(1.6, .7, .35, .4, .55, .65, .03, .04); EDGE = fing(1.45, .55, .25, .3, .45, .40, .03, .04); GRIP = fing(1.75, .75, .45, .5, .70, .75, .02, .05)
def set_hand(d, f):
    for n, v in zip(FN, f): j = M_.joint(n).id; d.qpos[M_.jnt_qposadr[j]] = np.clip(v, *M_.jnt_range[j])
    for a in ('index', 'middle', 'ring', 'little'): d.qpos[J_(a + '_dip')] = .7 * d.qpos[J_(a + '_pip')]
def zxy(R): return Ro.from_matrix(R).as_euler('ZXY')
def full_body(q, base, fr, fl, stance=None, feet=.115, toe=.10, report=True, plan=None):
    """q (n,19), base (n,3) in film units -> poses of all links (n+2, links, 7) with the picture before the first and after the last"""
    n = len(q); d = mujoco.MjData(M_); out = []; b = base.copy(); b[:, :2] /= K_; s_ = np.median(b, 0) if stance is None else np.array([stance[0] / K_, stance[1] / K_, stance[2]]); FT_ = []; bad = []; Q = []
    for sd in (1, -1): Y = RY(s_[2]); FT_.append((np.array([s_[0], s_[1], .09]) + Y @ np.array([0, sd * feet, 0]), Y @ RY(sd * toe)))
    lq = [np.array([J_(f'{s}_{l}') for l in LEG]) for s in ('left', 'right')]; lv = [np.array([V_(f'{s}_{l}') for l in LEG]) for s in ('left', 'right')]; an = [M_.body(f'{s}_ankle_roll').id for s in ('left', 'right')]; rg = [np.array([M_.jnt_range[M_.joint(f'{s}_{l}').id] for l in LEG]) for s in ('left', 'right')]
    d.qpos[:] = M_.qpos0
    for s in (0, 1): d.qpos[lq[s]] = [-.4, 0, 0, .8, -.4, 0]
    d.qpos[J_('cup'):J_('cup') + 3] = [0, 0, -5]
    for k in range(-1, n + 1):
        i = int(np.clip(k, 0, n - 1)); h, l, w, ny, nd = q[i, :5]; yw = b[i, 2]; back = -.014 - .115 * (.775 - h) - .172 * l + .013 * l ** 2; Y = RY(yw); P0 = Ro.from_euler('Y', l / 2).as_matrix(); d.qpos[:2] = b[i, :2] + (Y @ [back, 0, 0])[:2]; d.qpos[2] = h; d.qpos[3:7] = Ro.from_matrix(Y @ P0).as_quat()[[3, 0, 1, 2]]
        a, r, p = zxy(P0.T @ RY(w) @ Ro.from_euler('Y', l).as_matrix()); d.qpos[J_('waist_yaw')], d.qpos[J_('waist_roll')], d.qpos[J_('waist_pitch')] = a, r, p; d.qpos[J_('neck_yaw')] = 0.
        for s, o in (('left', 5), ('right', 12)):
            for jn, v in zip(('shoulder_pitch', 'shoulder_roll', 'shoulder_yaw', 'elbow', 'wrist_yaw', 'wrist_pitch', 'wrist_side'), q[i, o:o + 7]): d.qpos[J_(f'{s}_{jn}')] = v
        if plan is not None: FT_ = plan[i]
        for s in (0, 1):
            for _ in range(60 if k < 0 else 12):
                mujoco.mj_kinematics(M_, d); mujoco.mj_comPos(M_, d); e = np.r_[FT_[s][0] - d.xpos[an[s]], .3 * Ro.from_matrix(FT_[s][1] @ d.xmat[an[s]].reshape(3, 3).T).as_rotvec()]
                if np.linalg.norm(e) < 1e-4: break
                jp, jr = np.zeros((3, M_.nv)), np.zeros((3, M_.nv)); mujoco.mj_jacBody(M_, d, jp, jr, an[s]); A = np.r_[jp[:, lv[s]], .3 * jr[:, lv[s]]]; d.qpos[lq[s]] = np.clip(d.qpos[lq[s]] + np.linalg.solve(A.T @ A + 1e-4 * np.eye(6), A.T @ e), rg[s][:, 0], rg[s][:, 1])
            bad.append((np.linalg.norm(FT_[s][0] - d.xpos[an[s]]) * 1000, k))
        hl = {}
        for side, f in (('l', fl), ('r', fr)):
            set_hand(d, f[i]); mujoco.mj_kinematics(M_, d)
            if side == 'l':
                W = M_.body('right_wrist_side').id; Rw = d.xmat[W].reshape(3, 3); L = M_.body('left_wrist_side').id; Rl = d.xmat[L].reshape(3, 3)
                for f_ in FL: b_ = M_.body(f_).id; p_ = My @ (Rw.T @ (d.xpos[b_] - d.xpos[W])); R_ = My @ (Rw.T @ d.xmat[b_].reshape(3, 3)) @ My; hl[f_] = np.r_[d.xpos[L] + Rl @ p_, Ro.from_matrix(Rl @ R_).as_quat()[[3, 0, 1, 2]]]
        X = np.c_[d.xpos[1:], d.xquat[1:]]; t_, nk = NAMES.index('waist_pitch'), NAMES.index('neck_yaw'); A = Ro.from_quat(X[t_, 3:][[1, 2, 3, 0]]) * Ro.from_euler('Z', ny); N = Ro.from_euler('Y', nd); c = np.array([0, 0, .075]); X[nk, :3] += A.apply(c - N.apply(c)); X[nk, 3:] = (A * N).as_quat()[[3, 0, 1, 2]]; out.append(np.r_[X, [hl[f_] for f_ in FL]]); Q.append(d.qpos.copy())
    Q = np.array(Q)[1:-1]; v = {n_: np.abs(np.gradient(Q[:, J_(n_)])).max() * FR for n_ in RB.names}
    if report: print('  foot error mm max', round(max(bad)[0], 1), 'at', max(bad)[1], '| fastest joints rad/s', sorted([(round(v_, 1), n_) for n_, v_ in v.items()])[-4:], '| waist roll', Q[:, J_('waist_roll')].min().round(2), Q[:, J_('waist_roll')].max().round(2))
    return np.array(out, np.float32), NAMES + ['lh_' + f for f in FL], Q
def steps(base, feet=.105, toe=.08, T=11, sw=8, lift=.04, tol=(.05, .20)):
    """feet that step after a moving stand: one at a time, only when the stand has gone on"""
    n = len(base); b = base.copy(); b[:, :2] /= K_; want = lambda k, sd: (lambda q: np.r_[q[:2] + (RY(q[2]) @ [0, sd * feet, 0])[:2], q[2] + sd * toe])(b[min(max(int(k), 0), n - 1)]); cur = {1: want(0, 1), -1: want(0, -1)}; out = []; mv = None; t0 = -99; last = -1
    for k in range(n):
        if mv is None and k - t0 >= T:
            for sd in (-last, last):
                w = want(k + sw + 5, sd); d = w - cur[sd]
                if np.linalg.norm(d[:2]) > tol[0] or abs(d[2]) > tol[1]: mv = (sd, cur[sd].copy(), w); t0 = k; last = sd; break
        z = {1: 0., -1: 0.}
        if mv is not None:
            u = (k - t0) / sw; v = u * u * (3 - 2 * u); sd = mv[0]; cur[sd] = mv[1] * (1 - v) + mv[2] * v; z[sd] = lift * math.sin(math.pi * min(u, 1)) ** 2
            if u >= 1: cur[sd] = mv[2]; mv = None
        out.append([(np.array([cur[sd][0], cur[sd][1], .09 + z[sd]]), RY(cur[sd][2])) for sd in (1, -1)])
    return out
def shapes(K, n):
    """hand shapes over time: [(picture, shape), ...]"""
    return np.array([keys(K, float(k)) for k in range(n)])
def rig(X, L, r):                                                                 # check: arm places against the fit
    J = dict(left_shoulder_pitch=5, right_shoulder_pitch=6, left_elbow=7, right_elbow=8, left_wrist_side=9, right_wrist_side=10); return {a: round(float(np.linalg.norm(X[1:-1, L.index(a), :3] * K_ - r['X'][:, j], axis=1).max() * 1000)) for a, j in J.items()}
if __name__ == '__main__':
    for a in ('D', 'F', 'G', 'G2'):
        r = pickle.load(open(f'WORK/dir/h_{a}.pkl', 'rb')); n = len(r['q']); X, L, Q = full_body(r['q'], r['base'], shapes([(0, RELAX)], n), shapes([(0, RELAX)], n)); print(a, X.shape, rig(X, L, r))
