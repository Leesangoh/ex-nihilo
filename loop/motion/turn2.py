"""film shot C: the whole row turns from facing the camera to its bench, in step, then looks down; 8 slightly different robots"""
from actors2 import *
def one_c(a):
    global _m
    if '_m' not in globals(): _m = model(rack=False)
    r = np.random.default_rng(a); j = [0., .06, -.05, .12, .03, .15, -.02, .09][a % 8]; hang = BodyRobot().hang; n = 244; T = n / FR + .15; w = 3.2; y0 = -np.pi / 2 + r.uniform(-.05, .05); G = 1.12 + r.uniform(-.05, .05); e = r.uniform(-.05, .05, 6)
    L = [(0, hang[0]), (4.6 + j, hang[0]), (6.2 + j, hang[0] + [-.08, .02, 0, -.10, 0, 0, 0]), (8.6 + j, hang[0] + [-.10, .02, 0, -.12, 0, 0, 0]), (10.2 + j, hang[0] + [-.32 + e[0], .02, 0, -.45 + e[1], 0, 0, 0])]; Rr = [(0, hang[1]), (4.6 + j, hang[1]), (6.4 + j, hang[1] + [-.06, -.02, 0, -.08, 0, 0, 0]), (10.2 + j, hang[1] + [-.12, -.04, 0, -.20, 0, 0, 0])]
    wy = [(0, 0.), (1.0 + j, 0.), (1.9 + j, .14), (3.6 + j, .10), (4.6 + j, 0.), (8.5 + j, 0.), (9.8 + j, -.32 + e[2])]
    p, i = run(_m, T, (-.76 + r.uniform(-.02, .02), .22 + r.uniform(-.02, .02), y0), [(0, (.775, 0.)), (5. + j, (.775, .02)), (6.6 + j, (.772, .10)), (8.6 + j, (.772, .12)), (10., (.77, .15))], Rr, L, [(0, OPEN)], vel=[(0, (0, 0, 0)), (1.15 + j, (.07, .055, G / w)), (1.15 + j + w, (0, 0, 0))], wy=wy, seed=a, rough=.3)
    X, Lk = poses(_m, p, n); t = np.clip(np.arange(-1, n + 1), 0, n - 1) / FR; ny = np.array([float(keys([(0, 0.), (.75 + j, 0.), (1.6 + j, .42), (3.2 + j, .30), (4.5 + j, 0.), (8.6 + j, 0.), (9.8 + j, -.12)], x)) for x in t]); nd = np.array([float(keys([(0, 0.), (4.4 + j, .02), (5.6 + j, .06), (7.4 + j, .42 + e[3]), (10., .46 + e[4])], x)) for x in t]); return a, i['up'], round(float(np.degrees(i['yaw']))), np.abs(p[:, :2] - p[0, :2]).max(0).round(2).tolist(), head(X, Lk, ny, nd), Lk
if __name__ == '__main__':
    import multiprocessing as mp
    with mp.get_context('fork').Pool(2) as P: R = P.map(one_c, range(8), chunksize=1)
    for r in R: print(r[:4])
    R = [r for r in R if r[1]]; np.savez_compressed('WORK/dir/rec/actors_C.npz', meta=json.dumps([dict(kind='turn', slot=i, links=r[5], mirror=False) for i, r in enumerate(R)]), **{f'x{i}': r[4] for i, r in enumerate(R)})
