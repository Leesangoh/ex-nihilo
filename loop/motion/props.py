"""the small bowl that the second robot of shot F lifts from its plate"""
from stage import *
import json
A = np.load('WORK/dir/rec/film_F.npz'); M = json.loads(str(A['meta'])); D = {k: A[k] for k in A.files if k != 'meta'}; i = [j for j, m in enumerate(M) if m['slot'] == '6,8'][0]; X = A[f'x{i}']; L = M[i]['links']; n = 128
px = {0: (1240, 745), 66: (1240, 745), 73: (1215, 700), 80: (1160, 660), 90: (1100, 612), 100: (1020, 640), 110: (940, 688), 120: (852, 732), 127: (785, 765)}; bot = {0: None, 66: None, 73: (.5, .7, -.4), 80: (.5, .5, -.7), 90: (.15, .15, -.97), 100: (.1, .2, -.97), 110: (.1, .3, -.95), 120: (.05, .4, -.9), 127: (.05, .5, -.85)}
P, Z = [], []
for k, p in px.items():
    h = X[k + 1, [L.index('left_wrist_side'), L.index('right_wrist_side')], :3].mean(0) * K_; d = depth('F', '6,8', max(k, 66), X[max(k, 66) + 1, [L.index('left_wrist_side'), L.index('right_wrist_side')], :3].mean(0) * K_) ; q = ray('F', '6,8', k, p, d); print(k, 'hands', h.round(2), 'bowl', q.round(2)); P.append(q); Z.append([0, 0, 1.] if bot[k] is None else -camdir('F', k, bot[k]))
K = list(px); P[0] = P[1] = ray('F', '6,8', 66, px[66], depth('F', '6,8', 66, P[1])); p, z = spl(K, P, n), spl(K, Z, n); z /= np.linalg.norm(z, axis=1, keepdims=True); p = p - .036 * z; D[f'x{i}_bowl'] = pad(pose7(p, Ro.concatenate([upto(z_) for z_ in z]))); M[i]['things'] = ['bowl']; np.savez_compressed('WORK/dir/rec/film_F.npz', meta=json.dumps(M), **D)
