"""Load along the teeth of the second gear stage. The thin sun gear is turned in at one end, so it twists and the teeth near that end take more.
Model: sun and planets as elastic shafts, teeth as springs along the face (20 N per mm width and um), ring gear rigid, plus a lead error of the gears.
Then the lead of the sun is ground with the opposite of its twist, and the contact stress is compared with what case-hardened teeth stand for a number of load peaks
(ISO 6336-2 and -5, grade MQ: 1500 MPa for ever, 2400 MPa for up to 100,000 peaks).    python3 gear_teeth.py -> gear_teeth.json"""
import json, sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'); from size import mesh
G, C, LIM, ERR = 80e3, 20e3, 1500., .004          # MPa, N/mm2, MPa, mm of lead error over the face, either way
def load(zs, zp, mod, b, n, Tsun, bore, grind=None, err=0., N=120):
    """w(y) in N/mm on one sun mesh; grind(y) = metal taken off the sun flank in mm"""
    rs, rp = zs * mod / 2, zp * mod / 2; J = lambda d, i=0: np.pi / 32 * (d ** 4 - i ** 4); ds = mod * (zs - 1.4); dp = mod * (zp - 1.4); h = b / N; y = (np.arange(N) + .5) * h
    ks, kp = G * J(ds) / h, G * J(dp, bore) / h; A = np.zeros((2 * N, 2 * N)); q = np.zeros(2 * N); e = (grind(y) if grind else 0 * y) + err * (y / b - .5)
    for i in range(N):
        s, p = i, N + i
        for a, k in ((s, ks), (p, kp)):
            for j in (a - 1, a + 1):
                if (a < N and 0 <= j < N) or (a >= N and N <= j < 2 * N): A[a, a] += k; A[a, j] -= k
        c = C * h; A[s, s] += n * c * rs * rs; A[s, p] -= n * c * rs * rp; A[p, p] += 2 * c * rp * rp; A[p, s] -= c * rs * rp; q[s] += n * c * rs * e[i]; q[p] -= c * rp * e[i]
    q[0] += Tsun; t = np.linalg.solve(A, q); w = C * (rs * t[:N] - rp * t[N:] - e); return y, w, rs * t[:N] - rp * t[N:]
def peaks(s):                                       # how many load peaks a tooth stands at this stress
    return '100,000' if LIM * 1.3 < s <= LIM * 1.6 and 5e7 * (LIM / s) ** 13.22 < 1e5 else 'no limit' if s <= LIM else 'none' if s > LIM * 1.6 else f'{float("%.1g" % (5e7 * (LIM / s) ** 13.22)):,.0f}'
def even_grind(zs, zp, mod, b, n, Tsun, bore):
    """lead that makes the load even at this torque: the twist of sun and planet under an even load, measured from the far end"""
    rs, rp = zs * mod / 2, zp * mod / 2; J = lambda d, i=0: np.pi / 32 * (d ** 4 - i ** 4); th = lambda y: Tsun / (G * J(mod * (zs - 1.4))) * (b - y) ** 2 / (2 * b)
    return lambda y: rs * th(y)                     # the planet is loaded by sun and ring alike and does not twist then
GEARS = [  # motor, stage, sun, planet, ring, planets, module, face, peak torque at the output, gear ratio after this stage, planet bore, known contact and bending stress under an even load (hand gears have shifted teeth)
    ('L', 1, 18, 24, 66, 3, .8, 11, 300, 1 + 83 / 21, 10), ('L', 2, 21, 31, 83, 4, 1., 14, 300, 1, 14), ('F', 1, 21, 33, 87, 4, .8, 5.8, 210, 1 + 87 / 33, 8), ('F', 2, 33, 27, 87, 5, .8, 10.9, 210, 1, 12),
    ('M', 1, 17, 33, 83, 4, .5, 8, 158, 1 + 83 / 25, 7), ('M', 2, 25, 29, 83, 4, .5, 25.5, 158, 1, 10), ('S', 1, 17, 17, 51, 4, .5, 7, 48, 1 + 51 / 21, 4.04), ('S', 2, 21, 15, 51, 3, .5, 25.5, 48, 1, 4.24),
    ('XS', 1, 15, 21, 57, 4, .25, 6, 11, 1 + 57 / 21, 2.5), ('XS', 2, 21, 18, 57, 3, .25, 19.9, 11, 1, 2.6)]
if __name__ == '__main__':
    out = {}
    for u, st, zs, zp, zr, n, mod, b, T, after, bore in GEARS:
        i = after * (1 + zr / zs); share = 1.25 if n < 5 else 1.4; a = (zs, zp, mod, b, n); eta = .97 if after == 1 else .97 ** 2
        def stress(t, gr):
            q = t / i * 1e3 * share; w = max((load(*a, q, bore, gr, e)[1] for e in (ERR, -ERR)), key=np.max); k = w.max() / (q / n / (zs * mod / 2) / b); m = mesh(t / i / eta, *a); return m[1] * k ** .5, m[0] * k, k
        steps = np.arange(.05, 1.001, .05); f = min(np.arange(0, 1.01, .05), key=lambda f: max(stress(t * T, even_grind(*a, f * T / i * 1e3 * share, bore))[0] for t in steps)); gr = even_grind(*a, f * T / i * 1e3 * share, bore)
        r, c = stress(T, None), stress(T, gr); worst = max(stress(t * T, gr)[0] for t in steps)
        out[f'{u} stage {st}'] = o = dict(peak_Nm=T, even_MPa=round(mesh(T / i / eta, *a)[1]), as_drawn=dict(load_factor=round(float(r[2]), 2), contact_MPa=round(r[0]), bending_MPa=round(r[1]), peaks_it_stands=peaks(r[0])),
            ground=dict(um_off_at_the_driven_end=round(float(gr(0.)) * 1e3, 1), load_factor=round(float(c[2]), 2), contact_MPa=round(c[0]), bending_MPa=round(c[1]), highest_contact_at_any_torque_MPa=round(worst), peaks_it_stands=peaks(max(c[0], worst))))
        print(u, st, o)
    json.dump(out, open('gear_teeth.json', 'w'), indent=1)
