"""records every robot that needs its own timetable, one file per shot: poses of all links at the pictures of the film"""
from plate import *
from door import make as door_make
import multiprocessing as mp
FR = 24000 / 1001; NF = dict(C=244, D=229, F=128, G=153)
def poses(m, p, n):
    d = mujoco.MjData(m); out = []; free = [m.jnt_qposadr[j] for j in range(m.njnt) if m.jnt_type[j] == 0]
    for k in range(-1, n + 1):
        t = max(k, 0) / FR / PDT; i = min(int(t), len(p) - 2); u = min(t - i, 1.); q = p[i] * (1 - u) + p[i + 1] * u
        for a in free: q[a + 3:a + 7] = p[i][a + 3:a + 7] if p[i][a + 3:a + 7] @ p[i + 1][a + 3:a + 7] < 0 else q[a + 3:a + 7]; q[a + 3:a + 7] /= np.linalg.norm(q[a + 3:a + 7])
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); out.append(np.c_[d.xpos[1:], d.xquat[1:]])
    return np.array(out, np.float32), [m.body(i).name for i in range(1, m.nbody)]
_M = {}
def M(k, **a):
    if k not in _M: _M[k] = model(**a)
    return _M[k]
def one(a):
    k, sh = a['kind'], a['shot']; n = NF[sh]; T = n / FR + .15; r = np.random.default_rng(a['seed']); hang = BodyRobot().hang; ex = {}
    if k == 'turn':                                                             # turns from facing the camera to its bench, stands, bows over the counter
        m = M('turn', rack=False); j = a['late']; w = 2.9; yaw = a.get('yaw0', -np.pi / 2); p, i = run(m, T, (a['x'], a['y'], yaw), [(0, (.775, 0.)), (6.9 + j, (.775, 0.)), (8.6 + j, (.768, .36)), (10.3, (.765, .42))], [(0, hang[1]), (9.0 + j, hang[1]), (10.6 + j, np.array([-.35, -.25, 0, -.9, 0, 0, 0]))], [(0, hang[0]), (9.0 + j, hang[0]), (10.6 + j, np.array([-.35, .25, 0, -.9, 0, 0, 0]))], [(0, OPEN)], vel=[(0, (0, 0, 0)), (.95 + j, (0, 0, (np.pi / 2 - .12) / w)), (.95 + j + w, (0, 0, 0))], seed=a['seed'], rough=.5); ok = i['up']; mir = False
    if k == 'door':
        m = M('door', mirror=True, door=dict(damp=3., fric=5., k=9.), rack=False); b, body, K, L, wy, bad = door_make(**a['d']); s = a.get('shift', 0.); sh_ = lambda q: q; p, i = run(m, T, b, sh_(body), sh_(K), sh_(L), [(-3, OPEN)], wy=sh_(wy), door0=np.radians(a['d']['t0']), rough=.1, seed=a['seed'], lead=3.2, rec0=1.); ok = i['up'] and i['door'] > 80; mir = True; ex['door'] = np.degrees(p[50:, i['dq']])[::25].round().tolist() if len(p) else None; p = p[int((1. - s) / PDT):] if len(p) else p
    if k == 'cup': q = g_trial(dict(base=a['base'], pi=a['pi'], t0=a['t0'], seed=a['seed'], T=T, keep=True)); m = globals()['_cupmod']._g; p, ok, mir = q.get('p'), q['ok'], True; ex['err'] = q.get('err')
    if k == 'plate': q = f_trial(dict(base=a['base'], pi=a['pi'], t0=a['t0'], T=T, seed=a['seed'], path=a['path'], lead=max(3.2, 3.8 - a['t0']), keep=True, tl=a.get('tl', 1.))); m = globals()['_plmod']._f; p, ok, mir = q.get('p'), q['ok'], False; ex['err'] = q.get('err')
    if not ok or p is None: return a, None, None, ex
    X, L = poses(m, p, n); ex.update(mirror=mir, base=[p[0, :2].round(2).tolist(), p[-1, :2].round(2).tolist()]); 
    if k == 'plate': Pl = rows('plate', a['pi'], a['base'], path=a['path'])[0]; ex['stand'] = [*(Pl[0, 27:29] + (RY(a['base'][2]) @ [STAND[0], STAND[1], 0])[:2]).tolist(), a['base'][2]]
    return a, X, L, ex
import cup as _cupmod, plate as _plmod
def take(P, job_lists):
    """for each part tries its candidates until one works"""
    out = []
    flat = [(i, c) for i, L in enumerate(job_lists) for c in L]; res = P.map(one, [c for _, c in flat], chunksize=1); got = {}
    for (i, c), r in zip(flat, res):
        if r[1] is not None and i not in got: got[i] = r
    for i, L in enumerate(job_lists): print(L[0]['shot'], L[0]['kind'], L[0]['slot'], 'ok' if i in got else 'FAILED', got[i][3] if i in got else [r[3] for (j, _), r in zip(flat, res) if j == i][:3], flush=True)
    return [got[i] for i in got]
if __name__ == '__main__':
    J = []; r = np.random.default_rng(5)
    for v in range(8): J.append([dict(kind='turn', shot='C', slot=v, x=-.69 + r.uniform(-.03, .03), y=.60 + r.uniform(-.04, .04), late=[0., .15, -.1, .25, .05, .3, -.05, .2][v], seed=s, yaw0=-np.pi / 2 + r.uniform(-.06, .06)) for s in (v, v + 50)])
    B_ = dict(tilt=-.5, s=.04, push=.03, bx=-.57, byaw=.95, t0=12, t1=42); D = [dict(B_, y=.2, by=0.), dict(B_, y=.26, by=.06), dict(B_, y=.21, by=.01), dict(B_, y=.19, by=0.), dict(B_, y=.2, by=.01)]
    J += [[dict(kind='door', shot='D', slot='2,14', d=D[k], seed=s) for s in (0, 1, 2) for k in (0, 2, 3, 4)], [dict(kind='door', shot='D', slot='2,13', d=D[k], seed=s, shift=.35) for s in (4, 8, 10, 3, 0) for k in (0, 4)]]
    for sl, t0, off in (('18,12', 1.3, 0), ('18,11', 2.2, 3), ('18,10', .6, 5), ('18,9', 1.9, 7), ('18,8', 3.0, 9), ('18,13', 2.7, 11)):
        c = []
        for s in range(5):
            for bx, by, yw in ((-.36, -.15, 1.25), (-.36, -.22, 1.25), (-.34, -.18, 1.25)):
                pi = nearest('cup', *(RY(-yw) @ np.array([.14 - bx, .22 - by, 0]))[:2], 9)[(off + s) % 9]; c.append(dict(kind='cup', shot='G', slot=sl, base=(bx, by, yw), pi=int(pi), t0=t0, seed=off + s))
        J.append(c)
    P1 = [(.44, -.10, 1.16, .5, .775, 0., .25, 0., -.25), (.40, .0, 1.17, .7, .775, 0., .35, 0., -.55), (.40, .02, 1.17, .7, .775, 0., .4, 0., -.6), (.40, .02, 1.11, .8, .772, .03, .4, 0., -.6), (.40, .0, 1.08, 1.3, .77, .06, .45, 0., -.6)]; P2 = [(.44, -.10, 1.12, .5, .775, .02, .25, 0., -.25), (.41, -.02, 1.10, .5, .775, .03, .35, 0., -.5), (.42, -.02, 1.02, .9, .77, .06, .4, 0., -.5)]
    for sl, base, t0, path, off in (('4,8', (-.38, .08, -.35), -1.65, P1, 0), ('5,8', (-.38, .06, -.35), 1.25, P2, 2), ('6,8', (-.38, .06, -.6), 2.6, P2, 4), ('5,9', (-.38, .06, -.45), -.4, P1, 6), ('6,9', (-.38, .06, -.3), 1.7, P2, 8), ('7,8', (-.38, .06, -.5), .3, P1, 10)):
        J.append([dict(kind='plate', shot='F', slot=sl, base=base, t0=t0, path=path, pi=int(nearest('plate', *(RY(-base[2]) @ np.array([.10 - base[0], -.27 - base[1], 0]))[:2], 14)[(off + s) % 14]), seed=off + s) for s in range(4)])
    with mp.get_context('fork').Pool(int(os.environ.get('JOBS', 2))) as P: R = take(P, J)
    for sh in 'CDFG':
        G = [g for g in R if g[0]['shot'] == sh]
        if not G: continue
        W = [len(g[2]) for g in G]; np.savez_compressed(f'WORK/dir/rec/actors_{sh}.npz', meta=json.dumps([dict(kind=g[0]['kind'], slot=g[0]['slot'], links=g[2], **g[3]) for g in G]), **{f'x{i}': g[1] for i, g in enumerate(G)})
