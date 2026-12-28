"""python hfit.py NAME : body motion of a foreground robot from hand-set joint places, stand allowed to shift and turn over fixed feet"""
import sys, os; sys.path[:0] = ['WORK/pose', 'WORK/dir']
import fit as FT, heroes as H, pickle, torch, numpy as np, cv2
from fit import pts, spline, proj, cam, slot, LO, HI, S
NF = dict(C=244, D=229, F=128, G=153)
J = dict(LS=5, RS=6, LE=7, RE=8, LW=9, RW=10, LH=13, RH=14, LP=11, RP=12)
W0 = dict(LS=1., RS=1., LE=1., RE=1., LW=1.2, RW=1.2, LH=1., RH=1., HC=1., LP=.6, RP=.6)
JOB = dict(D=('D', '2,14', H.D, 1), G=('G', '18,12', H.G, .0), F=('F', '4,8', H.F, .4), G2=('G', '18,13', H.G2, 0), C=('C', '18,13', H.C, 0))
SCALE = {}
def head(X): return X[:, 3:5].mean(1) * .75 + X[:, 0] * .25                      # middle of the head
def hpts(q, b):
    X = pts(q, b); return torch.cat([X, head(X)[:, None]], 1)
def go(name, it=2500, kn=8, init=None, con=None, w2=1., bs=.10, by=.45, verb=True):
    s, sl, K, yw = JOB[name]; n = NF[s]; R = None if s == 'C' else [r for r in pickle.load(open(f'WORK/pose/fit_{s}.pkl', 'rb')) if r['slot'] == ('18,12' if name == 'G2' else '5,8' if name == 'F' else sl)][0]; ks = np.arange(n); cm = cam(s, list(ks)); o = torch.tensor([*slot(*map(int, sl.split(','))), 0.], dtype=torch.float32)
    if R is None: q0 = np.tile(np.array([.77, .03, 0, 0, .05] + [.05, .12, 0, -.35, 0, 0, 0] + [.05, -.12, 0, -.35, 0, 0, 0]), (n, 1)); b0 = np.array([-.75, .45, 0.]); yp = np.interp(ks, [0, 28, 60, 90, 110, 150, 190, 215, 243], [-1.57, -1.57, -1.2, -.55, -.12, -.08, -.12, -.35, -.85])
    else: kk = np.clip(ks, R['ks'][0], R['ks'][-1]); q0 = np.stack([np.interp(kk, R['ks'], R['q'][:, j]) for j in range(19)], 1); b0 = np.array(R['base'].mean(0)); yp = np.zeros(n)
    m, B = spline(n, kn); B = torch.tensor(B, dtype=torch.float32); mb, Bb = spline(n, 14); Bb = torch.tensor(Bb, dtype=torch.float32)
    if init is not None: b0 = np.array(init, float)
    FT.SC, FT.DZ, FT.SH, FT.SZ = float(os.environ.get('KF', 1.09)), .0, .18, .298; c0 = torch.linalg.lstsq(B, torch.tensor(q0, dtype=torch.float32)).solution; c0 = torch.minimum(torch.maximum(c0, LO + .02), HI - .02); u = torch.zeros_like(c0, requires_grad=True); db = torch.zeros(3, requires_grad=True); v = torch.zeros(mb, 3, requires_grad=True); sg = FT.SG
    I, A, P, Wt = [], [], [], []
    for k, d in K.items():
        for a, p in d.items(): I.append(k); A.append(J.get(a, 15)); P.append(p); Wt.append(W0[a])
    if name in 'F':                                                               # where the detector is good it fills the pictures between
        for i, k in enumerate(R['ks']):
            for j in (5, 6, 7, 8, 9, 10):
                if R['K'][i, j, 2] > .5: I.append(k); A.append(j); P.append(tuple(R['K'][i, j, :2])); Wt.append(.15)
    I, A = torch.tensor(I), torch.tensor(A); P = torch.tensor(P, dtype=torch.float32); Wt = torch.tensor(Wt); lk = torch.tensor([1., 1., w2, 1., 1.] + [1.] * 14)
    YP = torch.tensor(yp, dtype=torch.float32)
    op = torch.optim.Adam([dict(params=[u], lr=.04), dict(params=[db], lr=.01), dict(params=[v], lr=.006)])
    for i in range(it):
        if i == int(it * .7): [g.__setitem__('lr', g['lr'] * .25) for g in op.param_groups]
        c = c0 + u * sg; q = B @ c; ba = torch.tensor(b0, dtype=torch.float32) + db + Bb @ v + torch.stack([0 * YP, 0 * YP, YP], 1); X = hpts(q, ba); p, z = proj(X + o, cm); e = (p[I, A] - P) * (z[I, A] / cm[2])[:, None]; d2 = (e ** 2).sum(-1); g_ = torch.where(Wt > .2, .16, .08); L = (d2 / (d2 + g_ ** 2) * g_ ** 2 * Wt).sum() * 40
        a2 = u[2:] - 2 * u[1:-1] + u[:-2]; L = L + .10 * (a2 ** 2 * lk).sum(1).mean() + .03 * (u ** 2).sum(1).mean() + 40 * ((LO + .02 - c).clamp(min=0) ** 2 + (c - HI + .02).clamp(min=0) ** 2).sum(1).mean() + (db[:2] / .15).pow(2).sum() * .05 + (db[2] / .3) ** 2 * .05 + (v[:, :2] / bs).pow(2).sum(1).mean() * .05 + (v[:, 2] / by).pow(2).mean() * .05 + ((v[2:] - 2 * v[1:-1] + v[:-2]) / torch.tensor([.03, .03, .12])).pow(2).sum(1).mean() * .03
        Hp = torch.cat([X[:, 7:11], X[:, 13:15], 2 * X[:, 13:15] - X[:, 9:11]], 1); L = L + (torch.minimum(torch.minimum(.95 - Hp[..., 2], Hp[..., 0] + .05), .86 - Hp[..., 1].abs()).clamp(min=0) ** 2).sum(1).mean() * 200
        if con is not None: L = L + con(X, q, ba)
        op.zero_grad(); L.backward(); op.step()
    with torch.no_grad(): c = torch.minimum(torch.maximum(c0 + u * sg, LO), HI); q = torch.minimum(torch.maximum(B @ c, LO), HI); ba = torch.tensor(b0, dtype=torch.float32) + db + Bb @ v + torch.stack([0 * YP, 0 * YP, YP], 1); X = hpts(q, ba); p, z = proj(X + o, cm); e = ((p[I, A] - P) * (z[I, A] / cm[2])[:, None]).norm(dim=-1) * 1000; man = Wt > .2
    if verb: print(name, 'mm median', round(float(e[man].median())), 'worst', sorted([(round(float(e_)), int(i_), int(a_)) for e_, i_, a_ in zip(e[man], I[man], A[man])])[-8:], 'base', ba[::40].numpy().round(2).tolist())
    r = dict(name=name, shot=s, slot=sl, q=q.numpy(), base=ba.numpy(), px=p.numpy(), X=X.numpy(), I=I[man].numpy(), P=P[man].numpy()); pickle.dump(r, open(f'WORK/dir/h_{name}.pkl', 'wb')); return r
E_ = [(5, 6), (5, 7), (7, 9), (9, 13), (6, 8), (8, 10), (10, 14), (11, 12), (5, 11), (6, 12), (5, 15), (6, 15)]
def show(r, ks, out, w=640):
    cap = cv2.VideoCapture('WORK/sync/loop.mp4'); T = []
    for k in ks:
        cap.set(1, S[r['shot']][0] + k); f = cap.read()[1]; p = r['px'][k]
        for a, b in E_: cv2.line(f, tuple(int(x) for x in p[a]), tuple(int(x) for x in p[b]), (40, 60, 255) if a in (6, 8, 10) else (255, 120, 20) if a in (5, 7, 9) else (40, 200, 255), 4, cv2.LINE_AA)
        [cv2.circle(f, tuple(int(x) for x in P_), 7, (80, 255, 80), -1) for i_, P_ in zip(r['I'], r['P']) if i_ == k]; cv2.putText(f, str(k), (20, 60), 0, 2, (0, 0, 255), 4); T.append(cv2.resize(f, (w, w * 9 // 16), interpolation=cv2.INTER_AREA))
    while len(T) % 3: T.append(T[0] * 0)
    cv2.imwrite(out, np.vstack([np.hstack(T[i:i + 3]) for i in range(0, len(T), 3)]))
if __name__ == '__main__':
    import time; t = time.time()
    for a in sys.argv[1:]:
        r = go(a); show(r, dict(D=[0, 10, 20, 35, 50, 60, 75, 90, 100, 124, 154, 190], F=[0, 20, 40, 60, 80, 100], G=[0, 30, 62, 84, 96, 130], G2=[72, 84, 96, 110, 130, 150], C=[0, 30, 60, 90, 110, 130, 180, 210, 240])[a], f'WORK/dir/hs_{a}.jpg'); print(round(time.time() - t))
