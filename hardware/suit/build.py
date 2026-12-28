from garment import *
import time
O = {}; META = []
def hem(V, F, planes):
    '''cuts along planes n.x > d and moves the edge onto the plane, so that a hem is a clean line'''
    for (n, d, sel) in planes:
        n = np.array(n, float); h = V @ n - d; F = F[~((h[F].mean(1) > 0) & sel(V[F].mean(1)))]; E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, c = np.unique(E, axis=0, return_counts=True); b = np.unique(u[c == 1]); b = b[np.abs(h[b]) < .008]; V = V.copy(); V[b] -= h[b, None] * n
        k = np.unique(F); r = -np.ones(len(V), int); r[k] = np.arange(len(k)); V, F = V[k], r[F]
    return V, F
def cutz(V, F, f):
    k = ~f(V[F].mean(1)); F = F[k]; u = np.unique(F); r = -np.ones(len(V), int); r[u] = np.arange(len(u)); return V[u], r[F]
def add(name, parts, cut=None, soft=.03, blur=25, **k):
    t = time.time(); Pt = {l: sample(T) for l, T in parts.items()}; V, F, L = cover(Pt, **k); V, F = biggest(V, F, L)
    if cut: V, F = hem(V, F, cut)
    ls, W = weights(V, F, Pt, soft, blur); i = len(META); O[f'v{i}'], O[f'f{i}'], O[f'w{i}'] = V.astype(np.float32), F.astype(np.int32), W.astype(np.float32); META.append(dict(name=name, links=ls)); print(name, len(V), len(F), V.min(0).round(2), V.max(0).round(2), round(time.time() - t, 1), flush=True)
nk = lambda c, k: c != '#bc7a40'
import math
AP = math.radians(52)                                                              # the top is made with the arms held out, so that arm and trunk stay apart
def Rx(a): c, s_ = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
SH = {1: np.array([0, .18, 1.29]), -1: np.array([0, -.18, 1.29])}; RA = {1: Rx(AP), -1: Rx(-AP)}
top = dict(waist_pitch=tri('waist_pitch', nk)); REST2 = {}
for s, y in (('left', 1), ('right', -1)):
    for n in ('shoulder_pitch', 'shoulder_roll', 'shoulder_yaw'):
        T = tri(f'{s}_{n}'); top[f'{s}_{n}'] = (T - SH[y]) @ RA[y].T + SH[y]; REST2[f'{s}_{n}'] = ((RA[y] @ (np.array(P0[f'{s}_{n}']) - SH[y]) + SH[y]).tolist(), RA[y].tolist())
cut = [((0, 0, 1), 1.436, lambda c: c[:, 2] > 1.4)]
for y in (1, -1): n_ = RA[y] @ np.array([0, 0, -1.]); cut.append((n_, float(n_ @ SH[y]) + (1.29 - 1.062), (lambda y: lambda c: c[:, 1] * y > .20)(y)))
add('top', top, cut=cut, h=.0045, close=.016, soft=.028, blur=40)
META[-1]['rest'] = REST2
for s in ('left', 'right'):
    add(s + '_sleeve', {f'{s}_elbow': (lambda T: T[T[:, :, 2].mean(1) < 1.02 - .035])(tri(f'{s}_elbow', lambda c, k: c != '#f3efe8')), f'{s}_wrist_yaw': tri(f'{s}_wrist_yaw', lambda c, k: k != 'fabric')}, cut=[((0, 0, -1), -.80, lambda c: c[:, 2] > -9), ((0, 0, 1), .985, lambda c: c[:, 2] > -9)], h=.004, close=.016, soft=.03, blur=40)
    add(s + '_thigh', {f'{s}_hip_yaw': tri(f'{s}_hip_yaw')}, cut=[((0, 0, -1), -.455, lambda c: c[:, 2] > -9), ((0, 0, 1), .770, lambda c: c[:, 2] > -9)], h=.0045, close=.018)
    add(s + '_shin', {f'{s}_knee': (lambda T: T[T[:, :, 2].mean(1) < .46 - .045])(tri(f'{s}_knee'))}, cut=[((0, 0, -1), -.095, lambda c: c[:, 2] > -9)], h=.0045, close=.018)
np.savez_compressed('suit.npz', meta=json.dumps(META), rest=json.dumps(P0), **O)
