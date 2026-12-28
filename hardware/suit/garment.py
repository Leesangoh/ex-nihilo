"""turns the separate shells of the robot into continuous knit covers: one top (trunk, shoulders, upper arms), two forearm sleeves, thighs and shins.
Every cover is a smooth closed surface around the shells, with skin weights to the links below it, so that it bends without seams."""
import sys, json, numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage import measure
Z = np.load('../../film/robot_hand.npz'); K = json.loads(str(Z['keys']))
P0 = dict(waist_pitch=(0, 0, .992), neck_yaw=(0, 0, 1.38), waist_yaw=(0, 0, .93), pelvis=(0, 0, .83))
for s, y in (('left', 1), ('right', -1)):
    for n, p in dict(shoulder_pitch=(0, .18, 1.29), shoulder_roll=(0, .18, 1.29), shoulder_yaw=(0, .18, 1.16), elbow=(0, .18, 1.02), wrist_yaw=(0, .18, .88), hip_yaw=(0, .092, .74), hip_roll=(0, .092, .83), knee=(0, .092, .46), ankle_pitch=(0, .092, .09)).items(): P0[f'{s}_{n}'] = (p[0], y * p[1], p[2])
def tri(link, keep=lambda c, k: True):
    A = [(Z[f'v{i}'][Z[f't{i}']]) for i, (l, c, k) in enumerate(K) if l == link and keep(c, k)]; return np.concatenate(A) + np.array(P0[link])
def sample(T, step=.0025):
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; n = np.maximum(1, np.ceil(a / step ** 2)).astype(int); i = np.repeat(np.arange(len(T)), n); r = np.random.default_rng(0).random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; return T[i, 0] + r[:, :1] * (T[i, 1] - T[i, 0]) + r[:, 1:] * (T[i, 2] - T[i, 0])
def cover(parts, h=.004, close=.016, puff=.002, smooth=1.6, cut=None):
    """parts: {link: points}; closing radius bridges the gaps between shells"""
    P = np.concatenate(list(parts.values())); lo = P.min(0) - .05; n = np.ceil((P.max(0) + .05 - lo) / h).astype(int); occ = np.zeros(n, bool); occ[tuple(((P - lo) / h).round().astype(int).T)] = True
    d = nd.distance_transform_edt(~occ) * h; o = nd.binary_fill_holes(d < close)
    for ax in range(3):                                                             # tubes that are open at an end are filled slice by slice
        if ax == 2: o = np.stack([nd.binary_fill_holes(o[:, :, i]) for i in range(n[2])], 2)
    s = (nd.distance_transform_edt(~o) - nd.distance_transform_edt(o)) * h + close - puff; s = nd.gaussian_filter(s, smooth)
    V, F, N, _ = measure.marching_cubes(s, 0.); V = V * h + lo; F = F[:, ::-1] if ((np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * (V[F].mean(1) - V.mean(0))).sum(1).mean() < 0) else F
    return relax(V, F)
def relax(V, F, it=12):
    import scipy.sparse as sp
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); n = len(V); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); D = sp.diags(1 / np.asarray(A.sum(1)).ravel()); L = D @ A
    for _ in range(it): V = V + .5 * (L @ V - V); V = V - .53 * (L @ V - V)
    return V, F, L
def biggest(V, F, L):
    from scipy.sparse.csgraph import connected_components
    c, l = connected_components(L); k = np.argmax(np.bincount(l)); m = l == k; r = np.cumsum(m) - 1; f = m[F[:, 0]]; return V[m], r[F[f]]
def weights(V, F, parts, soft=.03, blur=25):
    import scipy.sparse as sp
    ls = list(parts); D = np.stack([cKDTree(parts[l][::3]).query(V)[0] for l in ls], 1); W = np.exp(-((D - D.min(1, keepdims=True)) / soft) ** 2); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = len(V); A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(blur): W = .5 * W + .5 * (A @ W)
    return ls, W / W.sum(1, keepdims=True)
