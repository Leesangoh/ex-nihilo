from actors import *
def f(x):
    d, s = x; m = M('door', mirror=True, door=dict(damp=3., fric=5., k=9.), rack=False); b, body, K, L, wy, bad = door_make(**d); p, i = run(m, 5., b, body, K, L, [(-3, OPEN)], wy=wy, door0=np.radians(12), rough=.1, seed=s); return i['up'] and i['door'] > 80
B_ = dict(tilt=-.5, s=.04, push=.03, bx=-.57, byaw=.95, t0=12, t1=42)
with mp.get_context('fork').Pool(2) as P:
    for y, by, pu, s_ in ((.2, 0., .03, .04), (.2, 0., .03, .07), (.2, 0., .015, .04), (.2, 0., .045, .055), (.17, 0., .03, .055), (.23, 0., .03, .055)):
        r = P.map(f, [(dict(B_, y=y, by=by, push=pu, s=s_), k) for k in range(12)]); print(y, by, pu, s_, sum(r), '/12', [k for k in range(12) if r[k]], flush=True)
