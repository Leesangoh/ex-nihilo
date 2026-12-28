"""things held: nearest places on hands, and small shifts that close the gap"""
from stage import *
TIPR = {'t3': np.array([0, .018, 0]), **{f'{f}3': np.array([0, 0, .017]) for f in ('index', 'middle', 'ring', 'little')}}
def tips(X, L, side):
    """finger ends and middle joints in film units, (n, 10, 3)"""
    p = '' if side == 'r' else 'lh_'; O = []
    for f in ('t', 'index', 'middle', 'ring', 'little'):
        a = L.index(p + f + '3'); o = TIPR[f + '3'].copy()
        if side == 'l': o[1] *= -1
        O.append(X[:, a, :3] + Ro.from_quat(X[:, a, 3:][:, [1, 2, 3, 0]]).apply(o)); O.append(X[:, L.index(p + f + '2'), :3])
    return np.stack(O, 1) * K_
PB = np.array([(.0, 0), (.041, 0), (.043, .006), (.066, .022), (.079, .048), (.083, .070)])
def dist(P, p, R):
    """distance of points P (m, 3) to the bowl's outside, standing at p with turn R; negative inside"""
    q = R.inv().apply(P - p); r = np.hypot(q[:, 0], q[:, 1]); z = q[:, 2]; best = np.full(len(q), 9.)
    for a, b in zip(PB[:-1], PB[1:]): t = np.clip(((r - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / ((b - a) ** 2).sum(), 0, 1); best = np.minimum(best, np.hypot(r - a[0] - t * (b[0] - a[0]), z - a[1] - t * (b[1] - a[1])))
    ins = (z > 0) & (z < .07) & (r < np.interp(z, PB[1:, 1], PB[1:, 0])); return np.where(ins, -best, best)
