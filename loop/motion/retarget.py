"""the film robot's motion moved to our smaller robot: same joint angles where possible, hands at the film's places near the counter, nothing inside the counter or the own body"""
import sys; sys.path.insert(0,'WORK/pose')
import fit as FT, torch, numpy as np
from fit import pts, spline
LO_, HI_ = FT.LO, FT.HI
def retarget(k, q, base, hand=1., it=350, counter=True, near=None, floorz=None, extra=None, knots=5, top=.94):
    """q (n,19) at every picture, base (n,3) film stand (kitchen frame). returns q2, base2"""
    q0 = torch.tensor(q, dtype=torch.float32); b0 = torch.tensor(base, dtype=torch.float32); FT.SC, FT.DZ, FT.SH, FT.SZ = 1.09, .02, .18, .298
    with torch.no_grad(): X0 = pts(q0, b0)
    m, B = spline(len(q), knots); B = torch.tensor(B, dtype=torch.float32); c0 = torch.linalg.lstsq(B, q0).solution; u = torch.zeros_like(c0, requires_grad=True); db = torch.zeros(3, requires_grad=True); op = torch.optim.Adam([dict(params=[u], lr=.02), dict(params=[db], lr=.004)]); W = torch.tensor([20., 2, 2, .5, .5] + [1., 1.5, .7, 1, .3, .3, .3] * 2)
    lo, hi = LO_.clone() + .02, HI_.clone() - .02; lo[0], hi[0] = .57, .775; lo[1] = 0.; FT.SC, FT.DZ = 1., 0.; G0 = X0[:, 13:15]; nr = torch.sigmoid((G0[..., 0] + .12) / .05) if counter else torch.zeros(len(q), 2)
    if near is not None: nr = torch.maximum(nr, torch.tensor(near, dtype=torch.float32))
    for i in range(it):
        q_ = B @ (c0 + u); b_ = b0 + db; X = pts(q_, b_); dq = q_ - q0; L = (dq ** 2 * W).sum(1).mean() + ((X[:, 13:15] - G0) ** 2).sum(-1).mul(nr).sum(1).mean() * 60 * hand + (((u[2:] - 2 * u[1:-1] + u[:-2])) ** 2).sum(1).mean() * 1.5 + (db[:2] ** 2).sum() * 2 + db[2] ** 2 * 4 + (((lo - q_).clamp(min=0) + (q_ - hi).clamp(min=0)) ** 2).sum(1).mean() * 200
        P = torch.cat([X[:, 7:11], X[:, 13:15], 2 * X[:, 13:15] - X[:, 9:11]], 1); r = torch.tensor([.055, .055, .05, .05, .055, .055, .03, .03])
        if counter:                                                             # a hand that would be inside the counter goes up or out, whichever is nearer
            up = top + r - P[..., 2]; out_ = P[..., 0] + r + .03; oy = .82 + r - P[..., 1].abs(); L = L + (torch.minimum(torch.minimum(up, out_), oy).clamp(min=0) ** 2).sum(1).mean() * 900
        c, s = torch.cos(-b_[:, 2] - q_[:, 2]), torch.sin(-b_[:, 2] - q_[:, 2]); d = P[..., :2] - (X[:, None, 11, :2] + X[:, None, 12, :2]) / 2; f = d[..., 0] * c[:, None] - d[..., 1] * s[:, None]; l = d[..., 0] * s[:, None] + d[..., 1] * c[:, None]; low = torch.sigmoid((1.0 - P[..., 2]) / .03); e = torch.sqrt((f / .17) ** 2 + (l / .23) ** 2 + 1e-6); L = L + ((1 - e).clamp(min=0) ** 2 * low).sum(1).mean() * 12
        t = (X[:, 5] + X[:, 6]) / 2; dc = P[:, 2:] - t[:, None]; fc = dc[..., 0] * c[:, None] - dc[..., 1] * s[:, None]; lc = dc[..., 0] * s[:, None] + dc[..., 1] * c[:, None]; L = L + ((1 - torch.sqrt((fc / .17) ** 2 + (lc / .20) ** 2 + 1e-6)).clamp(min=0) ** 2 * (1 - low[:, 2:])).sum(1).mean() * 12
        if extra is not None: L = L + extra(q_, b_, X)
        op.zero_grad(); L.backward(); op.step()
    with torch.no_grad(): q_ = torch.minimum(torch.maximum(B @ (c0 + u), lo), hi); X = pts(q_, b_); e = (X[:, 13:15] - G0).norm(dim=-1)
    return q_.numpy(), (b0 + db.detach()).numpy(), X.numpy(), e.numpy()
if __name__ == '__main__':
    from mocap import *
    F = pickle.load(open('WORK/pose/fit_G.pkl', 'rb')); m = model(rack=False)
    for R in F[:3]:
        k, q = dense(R); b = np.repeat(R['base'].mean(0)[None], len(k), 0); q2, b2, X, e = retarget(k, q, b); tb = tables(k, q2); T = (k[-1] + 1) / FR; p, i = run(m, T, tuple(b2[0]), tb['body'], tb['right'], tb['left'], [(-3, OPEN)], wy=tb['wy'], rough=.2); J = lambda n: m.jnt_qposadr[m.joint(n).id]
        kk = np.clip(np.arange(len(p)) * PDT * FR, 0, len(k) - 1); print(R['slot'], i['up'], 'base', b[0].round(2), b2[0].round(2), 'angle change', np.degrees(np.abs(q2 - q)).mean(0).round(1)[[2, 5, 6, 7, 8, 12, 13, 14, 15]], 'hand cm', (100 * e.mean(0)).round(1), 'drift', np.abs(p[:, :2] - p[0, :2]).max(0).round(3), 'track', [np.degrees(np.abs(p[:, J(a)] - np.interp(kk, np.arange(len(k)), q2[:, o])).mean()).round(1) for a, o in (('waist_yaw', 2), ('left_shoulder_pitch', 5), ('left_elbow', 8), ('right_shoulder_pitch', 12), ('right_elbow', 15))], flush=True)
