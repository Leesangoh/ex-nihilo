"""shot C: the row turns to its benches. The front robot follows the film, the others do the same a little earlier or later -> rec/actors_C.npz"""
from stage import *
FT.HI[0] = .83
if __name__ == '__main__':
    r = load('C'); n = 244; k = np.arange(n); q0, b0 = r['q'].copy(), r['base'].copy(); I = lambda K, V: spl(K, V, n)
    q0[:, 3] = I([0, 12, 32, 60, 90, 110, 140, 185, 215, 243], [0, 0, .22, .30, .30, .22, .12, .05, .0, -.05]); q0[:, 4] = I([0, 60, 90, 130, 155, 185, 212, 243], [-.02, .03, .10, .10, .12, .38, .50, .52]); q0[:, 1] = I([0, 30, 60, 90, 150, 180, 215, 243], [.02, .02, .03, .03, .04, .06, .14, .15])
    from scipy.ndimage import gaussian_filter1d as g; q0[:, 2] = g(q0[:, 2], 4); q0[:, 9:12] *= .15; q0[:, 16:19] *= .15; q0[:, 5] = np.clip(q0[:, 5], -.6, .18); q0[:, 12] = np.clip(q0[:, 12], -.6, .18); w_ = .25; A_ = np.array([.0, .13, 0, -.32, 0, 0, 0]); q0[:, 5:12] = q0[:, 5:12] * w_ + A_ * (1 - w_); q0[:, 12:19] = q0[:, 12:19] * w_ + A_ * SG * (1 - w_); hang = BodyRobot().hang; q0[:, 5:19] = g(q0[:, 5:19], 4, axis=0); D = [2., -1.5, 1.5, 3.5, -1., 2.5, 1., 0.]; E = []
    for i in range(8):
        rg = np.random.default_rng(i); t = np.clip(k - D[i], 0, n - 1); W = lambda A: np.stack([np.interp(t, k, A[:, j]) for j in range(A.shape[1])], 1); q, b = W(q0), W(b0)
        if i != 7:
            b[:, :2] += rg.uniform(-.025, .025, 2); b[:, 2] += rg.uniform(-.05, .05); q[:, 4] += rg.uniform(-.06, .06) * np.clip((k - 150) / 30., 0, 1); u = np.clip((k - rg.uniform(195, 215)) / 40., 0, 1); u = u * u * (3 - 2 * u); a = rg.uniform(.2, .9, 2) if i != 5 else np.zeros(2); q[:, 5] -= .35 * a[0] * u; q[:, 8] -= .9 * a[0] * u; q[:, 12] -= .35 * a[1] * u; q[:, 15] -= .9 * a[1] * u; q[:, 1] += .08 * u * rg.uniform(0, 1.5)
        q = np.clip(q, np.array(FT.LO) + .01, np.array(FT.HI) - .01); q[:, 0] = .812 - .008 * (i % 3 == 1); fr = shapes([(0, fing(1.1, .45, .2, .3, rg.uniform(.15, .3), rg.uniform(.3, .5)))], n); fl = shapes([(0, fing(1.1, .45, .2, .3, rg.uniform(.15, .3), rg.uniform(.3, .5)))], n); X, L, Q = full_body(q, b, fr, fl, plan=steps(b), report=i in (0, 7)); E.append(dict(kind='turn', slot=i, X=X, L=L))
        if i == 7: rr = dict(r, q=q, base=b)
    save('C', E)
