"""python actors2.py F|G|D|C|lib : robots that move as in the film, simulated; writes rec/film_<shot>.npz (poses of all links at the film's pictures)"""
from retarget import retarget
from mocap import *
NF = dict(C=244, D=229, F=128, G=153)
LMAX = 20.
def head(X, L, ny, nd):
    """head turn and nod, laid on the simulated trunk"""
    a, b = L.index('waist_pitch'), L.index('neck_yaw')
    for i in range(len(X)): A = Ro.from_quat(X[i, a, 3:][[1, 2, 3, 0]]) * Ro.from_euler('Z', ny[i]); N = Ro.from_euler('Y', nd[i]); c = np.array([0, 0, .075]); X[i, b, :3] += (A.apply(c - N.apply(c))).astype(np.float32); Q = A * N; X[i, b, 3:] = Q.as_quat()[[3, 0, 1, 2]]
    return X
def poses(m, p, n):
    d = mujoco.MjData(m); out = []
    for k in range(-1, n + 1):
        t = max(k, 0) / FR / PDT; i = min(int(t), len(p) - 2); u = min(t - i, 1.); q = p[i] * (1 - u) + p[i + 1] * u
        for a in (3,): q[a:a + 4] /= np.linalg.norm(q[a:a + 4])
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); out.append(np.c_[d.xpos[1:], d.xquat[1:]])
    return np.array(out, np.float32), [m.body(i).name for i in range(1, m.nbody)]
RELAX = OPEN.copy()
def full(R, n):
    """one row per picture for the whole shot; where the robot was out of view its last pose is kept"""
    k, q = dense(R); kk = np.clip(np.arange(n), k[0], k[-1]) - k[0]; return q[kk]
def act(q, base, m, seed=0, T=None, rough=.2, **kw):
    n = len(q); b = np.repeat(np.asarray(base, float)[None], n, 0); q2, b2, X, e = retarget(np.arange(n), q, b, **kw); tb = tables(np.arange(n), q2); T = T or (n + 1) / FR
    p, i = run(m, T, tuple(b2[0]), tb['body'], tb['right'], tb['left'], [(-3, RELAX)], wy=tb['wy'], rough=rough, seed=seed); return q2, p, i
def head_smooth(q): from scipy.ndimage import gaussian_filter1d as g; return np.clip(g(q[:, 3], 3), -1., 1.), np.clip(g(q[:, 4], 3), -.35, .48)
def one(a):
    global _m
    if '_m' not in globals(): _m = model(rack=False)
    slot, q, base, seed = a; n = len(q); q2, p, i = act(q, base, _m, seed)
    if not i['up'] or len(p) < n / FR / PDT - 3: return slot, None, None, None
    X, L = poses(_m, p, n); ny, nd = head_smooth(q2); ix = np.clip(np.arange(-1, n + 1), 0, n - 1); X = head(X, L, ny[ix], nd[ix]); return slot, X, L, np.abs(p[:, :2] - p[0, :2]).max(0).round(3).tolist()
def save(name, R): np.savez_compressed(f'WORK/dir/rec/film_{name}.npz', meta=json.dumps([dict(kind='film', slot=s, links=L, mirror=False) for s, X, L, d in R]), **{f'x{i}': r[1] for i, r in enumerate(R)})
def library(n=26, T=20.2):
    r = np.random.default_rng(2); A = []
    for w in 'DFG':
        for R in pickle.load(open(f'WORK/pose/fit_{w}.pkl', 'rb')):
            if (w, R['slot']) in (('D', '2,14'), ('G', '18,9')) or R['mm'] > 60: continue
            k, q = dense(R); q = q.copy(); q[:, 2] += np.clip(R['base'][:, 2].mean() + 1.15, -.35, .35); s0 = 20 if R['K'][:3, 5:7, 2].min() < .3 else 0; A.append((w + R['slot'], q[s0:]))
    J = []; print(len(A), 'pieces'); N = int(T * FR)
    for i in range(n):
        o = list(r.permutation(len(A))); o = [j for j in [i % len(A)] + [x for x in o if x != i % len(A)]]; q = A[o[0]][1]; g = 30; c = 1
        while len(q) < N:
            b = A[o[c % len(o)]][1]; c += 1; u = np.linspace(0, 1, g + 2)[1:-1, None]; u = u * u * (3 - 2 * u); q = np.concatenate([q, q[-1:] * (1 - u) + b[:1] * u, b])
        J.append((f'lib{i}', q[:N], np.array([-.42 + r.uniform(-.04, .04), .42 + r.uniform(-.07, .07), -1.15 + r.uniform(-.08, .08)]), i))
    return J
if __name__ == '__main__':
    import multiprocessing as mp, time
    w = sys.argv[1]; t = time.time()
    if w != 'lib': F = pickle.load(open(f'WORK/pose/fit_{w}.pkl', 'rb')); J = [(R['slot'], full(R, NF[w]), R['base'].mean(0), 0) for R in F if R['mm'] < 110 and (w, R['slot']) not in (('D', '2,14'), ('G', '18,12'))]
    else: J = library()
    if w == 'G': q_ = full([R for R in F if R['slot'] == '18,12'][0], NF[w]); J.append(('18,13', q_[np.clip(np.arange(NF[w]) - 62, 0, None)], [R for R in F if R['slot'] == '18,12'][0]['base'].mean(0) + np.array([-.18, 0, 0]), 5))
    with mp.get_context('fork').Pool(2) as P: R = P.map(one, J, chunksize=1)
    for s, X, L, d in R: print(s, 'FELL' if X is None else ('ok drift', d))
    R = [r for r in R if r[1] is not None and max(r[3]) < .25]; save(w, R); print(w, len(R), 'robots', round(time.time() - t))
