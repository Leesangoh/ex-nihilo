"""film shot F, robot 5,8: a bowl held between the two palms by contact alone, moved and turned as in the film"""
from retarget import retarget
from actors2 import *
import itertools
RB, HB = .068, .036
def model_b():
    s = mujoco.MjSpec.from_file(JOBS['cup']['xml'])
    for g in s.geoms:
        if g.name.startswith(('rack', 'rail')): g.contype = 0; g.conaffinity = 0
    b = s.body('cup')
    for g in list(b.geoms): s.delete(g) if hasattr(s, 'delete') else g.delete()
    b.add_geom(name='bowl', type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[RB, HB, 0], pos=[0, 0, HB], mass=.22, contype=6, conaffinity=5, friction=[1.3, .02, .001], condim=4, solref=[.012, 1.])
    s.option.impratio = 6; s.option.iterations = 30; s.memory = 2 ** 25; return s.compile()
def palm(C, yaw, pitch, roll, sq):
    """right hand beside a bowl centred at C: fingers forward (yaw) and down (pitch), palm to the left; roll turns the pair about the forward axis"""
    f = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), -math.sin(pitch)]); l = np.array([-math.sin(yaw), math.cos(yaw), 0]); Q0 = np.stack([l, np.cross(f, l), f], 1); Q = Ro.from_rotvec(f * roll).as_matrix() @ Q0; return C - Q[:, 0] * (RB + .041 - sq) - f * .085, Q
def track(q2, b, sq=.02, pitch=.35, fwd=.36, dz=0.):
    """centre of the bowl in the trunk's frame at film times; returns tables"""
    tb = tables(np.arange(len(q2)), q2); base = tuple(b); W = lambda t: float(keys(tb['wy'], max(t, 0.))); H = lambda t: keys(tb['body'], max(t, 0.)); M = np.diag([1, -1, 1.])
    K = [(0., (fwd + .06, -.10, .97 + dz)), (.9, (fwd + .05, -.10, .98 + dz)), (1.9, (fwd, -.02, 1.07 + dz)), (3.2, (fwd, .0, 1.08 + dz)), (4.4, (fwd, .0, 1.05 + dz)), (5.4, (fwd, .0, 1.02 + dz))]; RO = [(0., 0.), (.9, 0.), (1.9, .30), (2.6, .45), (3.4, .15), (4.4, .40), (5.4, .2)]
    kr, kl = [], []; xr = xl = None; bad = 0.
    for t in np.r_[0, np.arange(.3, 5.5, .3)]:
        c = keys(K, t); yw = base[2] + W(t); C = np.array([base[0], base[1], 0]) + RY(yw) @ np.array([c[0], c[1], 0]) + np.array([0, 0, c[2]]); ro = float(keys(RO, t)); P = palm(C, yw, pitch, ro, sq); xr, e, a = ik(P, base, H(t), xr, n=6 if xr is None else 2, wy=W(t)); bad = max(bad, e + a); kr.append((float(t), xr[2:]))
        Cm = M @ C; bm = (base[0], -base[1], -base[2]); P = palm(Cm, -yw, pitch, -ro, sq); xl, e, a = ik(P, bm, H(t), xl, n=6 if xl is None else 2, wy=-W(t)); bad = max(bad, e + a); kl.append((float(t), xl[2:] * SG))
        if t == 0: C0 = C
    return base, tb, kr, kl, C0, bad
def tb_run(a):
    global _b, _qb
    if '_b' not in globals(): _b = model_b(); R = [r for r in pickle.load(open('WORK/pose/fit_F.pkl', 'rb')) if r['slot'] == '5,8'][0]; q = full(R, 128); q[:, 0] = np.clip(q[:, 0] + .10, 0, .775); bb = np.repeat(R['base'].mean(0)[None], 128, 0); r_ = retarget(np.arange(128), q, bb); _qb = (r_[0], r_[1][0])
    q2, b = _qb; base, tb, kr, kl, C0, bad = track(q2, b, **{k: a[k] for k in ('sq', 'pitch', 'fwd', 'dz')}); T = 128 / FR + .15; b0, w0 = tb['body'][0][1], tb['wy'][0][1]
    wide = lambda x, s: x + np.array([0, s * .22, 0, 0, 0, 0, 0]); R1 = [(-3.2, wide(kr[0][1], -1)), (-1.3, wide(kr[0][1], -1)), (-.8, kr[0][1])] + kr; L1 = [(-3.2, wide(kl[0][1], 1)), (-1.3, wide(kl[0][1], 1)), (-.8, kl[0][1])] + kl
    p, i = hold_run(_b, T, base, [(-3.2, (.775, 0.)), (-1.6, b0)] + tb['body'], R1, L1, [(-3.2, 0.), (-1.6, w0)] + tb['wy'], C0 - [0, 0, HB], a.get('seed', 0)); r = dict(a, bad=round(bad), up=i['up'])
    if len(p): cq = i['cq']; r['z'] = p[::25, cq + 2].round(2).tolist(); r['ok'] = bool(i['up'] and p[-1, cq + 2] > .9)
    else: r['ok'] = False
    return (r, p, q2) if a.get('keep') else r
def hold_run(m, T, base, body, R1, L1, wy, C, seed):
    """run() with the bowl kept in place until the hands have closed on it (0.3 s before the film starts)"""
    import director as D
    step = mujoco.mj_step; cq = int(m.jnt_qposadr[m.joint('cup').id]); cv = int(m.jnt_dofadr[m.joint('cup').id]); lead = 3.2
    def st(m_, d):
        step(m_, d)
        if d.time < lead - .3: d.qpos[cq:cq + 7] = [*C, 1, 0, 0, 0]; d.qvel[cv:cv + 6] = 0
    mujoco.mj_step = st
    try: return run(m, T, base, body, R1, L1, [(-3, OPEN)], wy=wy, obj=[*C, 1, 0, 0, 0], lead=lead, rough=.1, seed=seed)
    finally: mujoco.mj_step = step
if __name__ == '__main__':
    import multiprocessing as mp
    C = [dict(sq=sq, pitch=pt, fwd=fw, dz=dz) for sq, pt, fw, dz in itertools.product((.03, .05, .07), (.2, .6), (.32, .40), (0., .08))]
    with mp.get_context('fork').Pool(2) as P: R = P.map(tb_run, C, chunksize=1)
    g = sorted([r for r in R if r['ok']], key=lambda r: r['bad']); print('held', len(g), 'of', len(R)); [print(r) for r in (g[:6] or R[:6])]
