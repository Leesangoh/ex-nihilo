"""the robots of the film that handle something: D 2,14 opens the dishwasher, G 18,12 picks up the glass. python stars.py D|G"""
import sys, os
from door2 import *
import cup as CU
GP = [(.47, -.14, 1.06, .75, .775, .05, .3, 0.), (.36, -.08, .92, .8, .765, .12, .5, 0.), (.32, -.02, .88, .9, .76, .14, .7, 0.), (.32, .0, .90, 1.2, .765, .12, .7, 0.)]
def gt(a):
    global _g, _q
    if '_g' not in globals(): _g = model(mirror=True, rack=False); R = [r for r in pickle.load(open('WORK/pose/fit_G.pkl', 'rb')) if r['slot'] == '18,12'][0]; q = full(R, 153); b = np.repeat((R['base'].mean(0))[None], len(q), 0); _q = retarget(np.arange(len(q)), q, b)[0]
    base, pi, t0, seed = a['base'], a['pi'], a['t0'], a['seed']; P, bad, n0 = rows('cup', pi, base, path=GP, lift=a.get('lift', 92)); tb = tables(np.arange(len(_q)), _q, mirror=True); hang = BodyRobot().hang
    R1 = [(-3., hang[1]), (-1.2, tb['right'][0][1])] + [k for k in tb['right'] if 0 <= k[0] < t0 - .75] + [(t0 - .1, P[0, 4:11])]; body = [(-3., (.775, 0.)), (t0 - .9, (.772, .05))] + body_of(P, t0); lf = tb['left']
    T = 153 / FR + .15; p, i = run(_g, T, base, body, R1, lf, [(-3, P[0, 11:27])], pick=dict(P=P, t0=t0, i0=0, n=n0), seed=seed, rough=.3); cq = i['cq']
    if not len(p): return dict(a, ok=False, err=9)
    e = float(np.linalg.norm(p[-1, cq:cq + 3] - P[-1, 27:30])); r = dict(a, bad=round(bad), ok=bool(i['up'] and e < .12 and p[-1, cq + 2] > .8), err=round(e, 3), z=p[::30, cq + 2].round(2).tolist(), drift=np.abs(p[:, :2] - p[0, :2]).max(0).round(2).tolist()); return (r, p, _q) if a.get('keep') else r
def out(name, slot, kind, m, p, q2, mirror, n):
    X, L = poses(m, p, n); ny, nd = head_smooth(q2); ix = np.clip(np.arange(-1, n + 1), 0, n - 1); X = head(X, L, (-1 if mirror else 1) * ny[ix], nd[ix]); np.savez_compressed(f'rec/actors_{name}.npz' if False else f'WORK/dir/rec/actors_{name}.npz', meta=json.dumps([dict(kind=kind, slot=slot, links=L, mirror=mirror)]), x0=X); print('saved', name, X.shape)
if __name__ == '__main__':
    import multiprocessing as mp; os.makedirs('WORK/dir/rec', exist_ok=True)
    if sys.argv[1] == 'D':
        B = dict(y=-.28, tilt=.4, s=.13, push=.13, adv=.55, shift=(.11, .10, 0))
        with mp.get_context('fork').Pool(2) as P: R = P.map(trial2, [dict(B, seed=s) for s in range(12)])
        for r in R: print(r['seed'], r['up'], r['door'], r['drift'])
        g = [r for r in R if r['up'] and max(r['door']) > 80]; F_ = np.array([12, 13, 18, 31, 48, 73, 90, 90, 90]); g.sort(key=lambda r: np.abs(np.array(r['door']) - F_).sum()); print('opened', len(g), 'of', len(R)); r, p, q2 = trial2(dict(B, seed=g[0]['seed'], T=229 / FR + .15, keep=True)); print(r['door'], r['up']); out('D', '2,14', 'door', model(mirror=False, door=DOOR, rack=False), p, q2, False, 229)
    else:
        C = [dict(base=(bx, by, yw), pi=int(pi), t0=.75, seed=s) for bx, by, yw in itertools.product((-.30, -.36), (-.14, -.22), (1.1, 1.25)) for pi in nearest('cup', *(RY(-yw) @ np.array([.17 - bx, .26 - by, 0]))[:2], 5) for s in (0,)]
        with mp.get_context('fork').Pool(2) as P: R = P.map(gt, C, chunksize=1)
        g = sorted([r for r in R if r['ok']], key=lambda r: r['err']); print('held', len(g), 'of', len(R)); [print(r) for r in g[:4]]; [print(r) for r in R[:2]]
        if g: r, p, q2 = gt(dict({k: g[0][k] for k in ('base', 'pi', 't0', 'seed')}, keep=True)); out('G', '18,12', 'cup', _g, p, q2, True, 153)
