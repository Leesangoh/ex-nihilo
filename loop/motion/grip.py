"""finger angles that close the hand round a glass whose axis runs along the fingers, by distance to its wall"""
from kin import *
def geo(f, d=[None]):
    if d[0] is None: d[0] = mujoco.MjData(M_); d[0].qpos[:] = M_.qpos0
    d = d[0]; set_hand(d, f); mujoco.mj_kinematics(M_, d); W = M_.body('right_wrist_side').id; Rw = d.xmat[W].reshape(3, 3); P = {}
    for a in ('t', 'index', 'middle', 'ring', 'little'):
        c = []
        for i in ((1, 2, 3)): b = M_.body(f'{a}{i}').id; c.append(Rw.T @ (d.xpos[b] - d.xpos[W]))
        b = M_.body(f'{a}3').id; tip = d.xpos[b] + d.xmat[b].reshape(3, 3) @ (np.array([0, .018, 0]) if a == 't' else np.array([0, 0, .017])); c.append(Rw.T @ (tip - d.xpos[W])); P[a] = np.array(c)
    return P
if __name__ == '__main__':
    for n, f in (('relax', RELAX), ('grip', GRIP), ('flat', FLAT)): P = geo(f); print(n); [print('  ', a, p.round(3).tolist()) for a, p in P.items()]
