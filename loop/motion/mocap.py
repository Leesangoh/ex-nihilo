"""plays body motion read from the film (pose/fit.py) on our robot in MuJoCo: arms, waist, height and lean are targets, balance and contacts are simulated"""
from cup import *
import pickle
FR = 24000 / 1001
def smooth(q, s=2.0):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(q, s, axis=0, mode='nearest')
def dense(R, s=3.0):
    """fit result as one row per film picture: height, lean, waist turn, neck turn, nod, left arm, right arm"""
    ks = np.array(R['ks']); k = np.arange(ks[0], ks[-1] + 1); q = np.stack([np.interp(k, ks, R['q'][:, j]) for j in range(19)], 1); q = smooth(q, s); q[:, 0] = np.clip(q[:, 0], .56, .775); q[:, 1] = np.clip(q[:, 1], 0, .87); return k, q
def tables(k, q, mirror=False, dt=0., slow=1.):
    t = k / FR * slow + dt; L, Rr = q[:, 5:12].copy(), q[:, 12:19].copy(); wy = q[:, 2].copy(); s_ = 2
    lo, hi = LO + .03, HI - .03; Rr = np.clip(Rr, lo, hi); L = np.clip(L * SG, lo, hi) * SG
    if mirror: L, Rr = Rr * SG, L * SG; wy = -wy
    f = lambda A: [(float(t[i]), A[i]) for i in range(0, len(t), s_)]; return dict(body=[(float(t[i]), (q[i, 0], q[i, 1])) for i in range(0, len(t), s_)], right=f(Rr), left=f(L), wy=[(float(t[i]), float(wy[i])) for i in range(0, len(t), s_)])
if __name__ == '__main__':
    import time
    F = pickle.load(open('WORK/pose/fit_G.pkl', 'rb')); m = model(rack=False)
    for R in F[:3]:
        k, q = dense(R); b = R['base'].mean(0); tb = tables(k, q); t0 = time.time(); T = (k[-1] + 1) / FR
        p, i = run(m, T, (b[0], b[1], b[2]), tb['body'], tb['right'], tb['left'], [(-3, OPEN)], wy=tb['wy'], rough=.2); J = lambda n: m.jnt_qposadr[m.joint(n).id]; N = BodyRobot().names; ii = np.arange(len(p)); kk = np.clip((ii * PDT * FR), 0, len(k) - 1); 
        er = [np.degrees(np.abs(p[:, J(f'{s}_{a}')] - np.interp(kk, np.arange(len(k)), q[:, o + n_])).mean()).round(1) for s, o in (('left', 5), ('right', 12)) for n_, a in enumerate(('shoulder_pitch', 'shoulder_roll', 'shoulder_yaw', 'elbow'))]
        print(R['slot'], i['up'], 'mean arm error deg', er, 'waist', np.degrees(np.abs(p[:, J('waist_yaw')] - np.interp(kk, np.arange(len(k)), q[:, 2])).mean()).round(1), 'drift', np.abs(p[:, :2] - p[0, :2]).max(0).round(3), 'speed', np.abs(np.gradient(p[:, J('left_elbow')], PDT)).max().round(1), round(time.time() - t0, 1))
