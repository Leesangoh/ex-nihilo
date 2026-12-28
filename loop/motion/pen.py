"""how deep the hands' finger places (skin) are inside the dishwasher door, shot D"""
from hold import *
BX = [(np.array([.0, 0, .35]), np.array([.015, .296, .35]))]
def doorbox():
    import re; s = open('WORK/sync/v4/film_v10.py').read(); return s
def sd(P, k, th):
    """signed distance to the door's slab at angle th, in film units; P (m,3) bench frame"""
    R = Ro.from_rotvec([0, -th, 0]); q = R.inv().apply(P - np.array([-.005, -.36, .115])); c, h = DB; d = np.abs(q - c) - h; return np.where((d < 0).all(1), d.max(1), np.linalg.norm(np.maximum(d, 0), axis=1)), q
DB = (np.array([.0, 0, .35]), np.array([.015, .296, .35]))
if __name__ == '__main__':
    A = np.load('WORK/dir/rec/actors_D.npz'); M = json.loads(str(A['meta'])); X, L = A['x0'].astype(float), M[0]['links']; D_ = A['x0_door']; th = np.array([-Ro.from_quat(d[3:][[1, 2, 3, 0]]).as_rotvec()[1] for d in D_])
    for s, p in (('right', ''), ('left', 'lh_')):
        for k in range(0, 80, 6):
            P = []; N = []
            for f in ('t', 'index', 'middle', 'ring', 'little'):
                a = [L.index(p + f + str(i)) for i in (1, 2, 3)]; o = TIPR[f + '3'].copy(); o[1] *= -1 if s == 'left' else 1; J_ = X[k + 1, a, :3]; e = J_[2] + Ro.from_quat(X[k + 1, a[2], 3:][[1, 2, 3, 0]]).apply(o)
                for u, v in ((J_[0], J_[1]), (J_[1], J_[2]), (J_[2], e)):
                    for w in (0, .5, 1): P.append(u * (1 - w) + v * w); N.append(f)
            w = X[k + 1, L.index(s + '_wrist_side'), :3]; h = X[k + 1, L.index(p + 'middle0'), :3]; P += [w * (1 - u) + h * u for u in (.3, .6, 1.)]; N += ['palm'] * 3
            d, q = sd(np.array(P) * K_, k, th[k + 1]); g = d - R_F * K_; i = g.argmin(); print(s, k, 'door deg', round(float(np.degrees(th[k + 1]))), 'nearest mm', round(1000 * g[i]), N[i], '| inside:', {n: round(1000 * min(g[j] for j in range(len(N)) if N[j] == n)) for n in dict.fromkeys(N) if min(g[j] for j in range(len(N)) if N[j] == n) < -1})
