"""the dishwasher door opened in the film's own posture: trunk, head and right arm follow the film, the left hand hooks the door's top edge and pulls it; afterwards both arms follow the film again"""
from retarget import retarget
from actors2 import *
from door import hook
import itertools
REL_ = 44; UP = False; LX, LZ = -.05, .09
DOOR = dict(damp=2.2, fric=3.5, k=7.)
def prep(slot='2,14', shift=(0, 0, 0)):
    R = [r for r in pickle.load(open('WORK/pose/fit_D.pkl', 'rb')) if r['slot'] == slot][0]; q = full(R, 229); b = np.repeat((R['base'].mean(0) + np.array(shift))[None], len(q), 0); 
    import torch
    k_ = np.arange(len(q)); th = np.radians(np.interp(k_ / FR, [0, 1., 1.5, 2., 2.25, 2.8], [12, 15, 21, 33, 40, 70])); G = torch.tensor(np.stack([-.005 - .7 * np.sin(th) + LX, np.full(len(q), -.02), np.maximum(.115 + .7 * np.cos(th), .4) + LZ], 1), dtype=torch.float32); w_ = torch.tensor(np.clip((REL_ - k_) / 10., 0, 1), dtype=torch.float32); top = torch.tensor(.115 + .7 * np.cos(th), dtype=torch.float32); xt = torch.tensor(-.005 - .7 * np.sin(th), dtype=torch.float32)
    ex = lambda q_, b_, X: (((X[:, 13] - G) ** 2).sum(-1) * w_).mean() * 80
    q2, b2, X, e = retarget(np.arange(len(q)), q, b, extra=ex); return q2, b2[0], X
def make2(q2, b, y=-.25, tilt=-.5, s=.04, push=.03, t0=12, t1=40, rel=2.05, adv=0.):
    tb = tables(np.arange(len(q2)), q2, mirror=False); base = tuple(b); K = []; B1 = []; bad = 0.; x = None; HL = lambda t: keys(tb['body'], max(t, 0.)); W = lambda t: float(keys(tb['wy'], max(t, 0.)))
    tt = np.linspace(0, rel, 11); th = np.radians(np.interp(tt + adv, [0, 1., 1.5, 2., 2.25], [t0, t0 + 3, t0 + 9, t0 + 21, t1])); pre = hook(np.radians(t0), y, tilt, s, off=-.045)
    for t, P in ((-1.1, (pre[0] + np.array([-.02, 0, .15]), pre[1])), (-.45, pre)): x, e, a = ik(P, base, None, x, n=8 if x is None else 3, wy=W(t)); bad = max(bad, e + a); K.append((t, x[2:])); B1.append((t, tuple(x[:2])))
    for t, a_ in zip(tt, th): x, e, a = ik(hook(a_, y, tilt, s, off=.02 + push), base, None, x, n=2, wy=W(t)); bad = max(bad, e + a); K.append((t, x[2:])); B1.append((t, tuple(x[:2])))
    up = K[-1][1] + np.array([-.35, 0, 0, -.25, 0, 0, 0]); K += ([(rel + .3, up)] + [k for k in tb['right'] if k[0] > rel + .85]) if UP else ([(rel + .12, K[-1][1])] + [k for k in tb['right'] if k[0] > rel + .62]); b0 = B1[0][1]; body = B1 + [k for k in tb['body'] if k[0] > rel + .7]; w0 = tb['wy'][0][1]; return base, [(-3.2, (.775, 0.)), (-2.4, (.775, 0.)), (-1.2, b0)] + body, K, tb['left'], [(-3.2, 0.), (-2.4, 0.), (-1.2, w0)] + tb['wy'], bad
def trial2(a):
    global _m, _pc
    if '_m' not in globals(): _m = model(mirror=False, door=DOOR, rack=False); _pc = {}
    sh = a.pop('shift', (0, 0, 0)); seed = a.pop('seed', 0); T = a.pop('T', 4.6); keep = a.pop('keep', False)
    if sh not in _pc: _pc[sh] = prep(shift=sh)
    q2, b, X = _pc[sh]; base, body, K, L, wy, bad = make2(q2, b, **a); r = dict(a, shift=sh, seed=seed, bad=round(bad))
    if bad > 80: return dict(r, up=False, door=[0])
    p, i = run(_m, T, base, body, K, L, [(-3, OPEN)], wy=wy, door0=np.radians(a.get('t0', 12)), rough=.1, lead=3.2, seed=seed); dd = np.degrees(p[:, i['dq']]) if len(p) else np.zeros(1); g = lambda k: round(float(dd[min(k, len(dd) - 1)])); r.update(up=i['up'], door=[g(k) for k in (0, 25, 50, 75, 100, 125, 150, 175, 229)], drift=np.abs(p[:, :2] - p[0, :2]).max(0).round(2).tolist() if len(p) else None)
    return (r, p, q2) if keep else r
if __name__ == '__main__':
    import multiprocessing as mp
    C = [dict(y=y, tilt=.4, s=s, push=pu, shift=sh, adv=ad) for y, s, pu, sh, ad in itertools.product((-.22, -.28), (.10, .13), (.10, .13), ((.08, .06, 0), (.11, .10, 0), (.08, .1, 0), (.08, .06, -.2), (.11, .1, -.25)), (.35, .45))]
    with mp.get_context('fork').Pool(2) as P: R = [r for r in P.imap_unordered(trial2, C)]
    F_ = np.array([12, 13, 18, 31, 48, 73, 90, 90, 90]); R.sort(key=lambda r: np.abs(np.resize(r['door'], 9) - F_).sum()); print(len(R), 'bad ok', sum(r['bad'] < 80 for r in R), 'opened', sum(max(r['door']) > 80 for r in R)); [print(r) for r in R[:12]]; print(sorted(r['bad'] for r in R)[:10])
