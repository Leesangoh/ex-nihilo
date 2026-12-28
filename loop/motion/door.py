from director import *
import itertools
def hook(th, y, yaw=0., s=.05, off=.02):
    f = np.array([np.sin(th), 0, -np.cos(th)]); t = np.array([-np.cos(th), 0, -np.sin(th)]); top = np.array([HX - LEN * np.sin(th), y, HZ + LEN * np.cos(th)]); Q = np.stack([t, np.cross(f, t), f], 1); Q = Ro.from_rotvec(t * yaw).as_matrix() @ Q; return top - Q[:, 2] * s - t * off, Q
FR = 24000 / 1001
def make(y=.25, tilt=0., s=.05, by=0., byaw=.95, tw0=.2, tw1=.2, push=.04, t0=10, t1=34, seed=0, T=9.55, bx=-.6, q=False):
    base = (bx, by, byaw); B2 = [(2.65, (.72, .55)), (3.0, (.64, .85)), (3.5, (.62, .87)), (4.4, (.71, .45)), (6.0, (.70, .45)), (7.5, (.63, .82)), (9.6, (.60, .87))]
    wy = [(-.5, tw0), (0, tw0), (2.0, tw1), (3.4, tw1), (4.6, 0.), (9.6, .1)]
    tt = np.linspace(0, 2.25, 11); th = np.radians(np.interp(tt, [0, 1.0, 1.5, 2.0, 2.25], [t0, t0 + 3, t0 + 9, t0 + 21, t1])); x = None; bad = 0.; K = []
    pre = hook(np.radians(t0), y, tilt, s, off=-.045); B1 = []; sh = lambda t, x: B1.append((t, tuple(x[:2])))
    for t, P in ((-1.1, (pre[0] + np.array([-.02, 0, .15]), pre[1])), (-.45, pre)):
        x, e, a = ik(P, base, None, x, n=8 if x is None else 3, wy=float(keys(wy, t))); bad = max(bad, e + a); K.append((t, x[2:])); sh(t, x)
    for t, a_ in zip(tt, th): x, e, a = ik(hook(a_, y, tilt, s, off=.02 + push), base, None, x, n=2, wy=float(keys(wy, t))); bad = max(bad, e + a); K.append((t, x[2:])); sh(t, x)
    body = [(-3., (.775, 0.))] + [(-1.6, B1[0][1])] + B1 + B2
    K += [(2.6, np.array([-.55, -.30, 0, -1.2, 0, 0, 0])), (3.2, np.array([-1.0, -.30, .1, -.9, 0, 0, 0])), (4.6, np.array([-.95, -.35, .1, -.9, 0, .2, 0])), (6.0, np.array([-1.1, -.35, .1, -.8, 0, .2, 0])), (7.6, np.array([-.9, -.3, 0, -.8, 0, 0, 0]))]
    L = [(-1, np.array([.1, .30, 0, -.8, 0, 0, 0])), (1.2, np.array([-.35, .35, 0, -1.2, .3, 0, 0])), (2.0, np.array([-.5, .35, 0, -1.2, .3, 0, 0])), (3.2, np.array([-.8, .3, 0, -.7, 0, 0, 0])), (4.6, np.array([-.4, .3, 0, -1.2, 0, 0, 0])), (7.6, np.array([-.7, .3, 0, -.8, 0, 0, 0]))]
    return base, body, K, L, wy, bad
def trial(a):
    global _m
    if '_m' not in globals(): _m = model(mirror=True, door=dict(damp=float(os.environ.get('DAMP', 3)), fric=5., k=9.), rack=False)
    b, body, K, L, wy, bad = make(**a)
    if bad > 60: return None
    p, i = run(_m, 5., b, body, K, L, [(-3, OPEN)], wy=wy, door0=np.radians(a.get('t0', 10)), rough=0.); dd = np.degrees(p[:, i['dq']]) if len(p) else np.zeros(1); g = lambda k: round(float(dd[min(k, len(dd) - 1)])); return dict(a=a, bad=round(bad), up=i['up'], door=[g(k) for k in (0, 25, 50, 75, 100, 125, 150, 249)], drift=np.abs(p[:, :2] - p[0, :2]).max(0).round(2).tolist() if len(p) else None)
if __name__ == '__main__':
    import multiprocessing as mp
    C = [dict(y=y, tilt=ti, s=.04, push=pu, bx=bx, byaw=byaw, by=by, t0=t0, t1=t0 + 30) for y, ti, pu, bx, byaw, by, t0 in itertools.product((.14, .20, .26), (-.5, -.9), (.03, .06), (-.50, -.57), (.95, 1.15), (0., .06), (12, 15))]
    with mp.Pool(2) as P: R = [r for r in P.imap_unordered(trial, C) if r]
    R.sort(key=lambda r: -max(r['door'][:7])); print(len(C), len(R), 'opened >35:', sum(max(r['door'][:7]) > 35 for r in R)); [print(r) for r in R[:8]]
