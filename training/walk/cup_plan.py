"""Reference motions for one job: take a cup from the counter, turn it over, set it upside down in the upper dishwasher rack.

    python -m walk.cup_plan --tries 1200 --jobs 48        writes robot/cup_plans.npz

World: x into the counter, y left, z up, counter front at x = 0. The robot stands at (PX, PY) facing +x. Every plan is joint angles
from inverse kinematics plus a carrying path picked from random tries that keeps hand, arm and cup off everything. A plan is kept only if
playing it back in MuJoCo, with nothing disturbed, ends with the cup upside down in its place.
"""
import argparse, json, os, sys
import mujoco, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from walk.robot import ROOT

XML, META, LIB = (os.path.join(ROOT, f) for f in ("cup.xml", "cup_meta.json", "cup_plans.npz")); LIB = os.environ.get("CUP_LIB", LIB)
I = json.load(open(META)); D = np.pi / 180; ORG = np.array([j["origin"] for j in I["arm"]]); AX = np.array([j["axis"] for j in I["arm"]]); LO, HI = (np.array([j[k] for j in I["arm"]]) for k in ("lo", "hi"))
FLIP = np.diag([-1., 1., -1.]); REST = np.array([-.5, -.25, 0, -1., 0, 0, 0]); G = {k: np.array(v) for k, v in I["grasp"].items()}; SPIN1, SPIN2 = (45, 121, 15), (90, 166, 15); PX, PY = float(os.environ.get("CUP_PX", -.38)), .12; TC = 1.5; TEND = TC + 3.6; PDT = .02
KP, KD, PEAK = (np.array(I[k], float) for k in ("kp", "kd", "peak"))
WMAX = float(os.environ.get("CUP_WMAX", 60)) * D                     # the two wrist rods: |pitch| + 1.2 |side| may not be more than 62 degrees
wrist = lambda q: np.abs(q[..., 5]) + 1.2 * np.abs(q[..., 6])
CMD = G["cmd"]; OPEN = np.r_[CMD[0], 20 * D, 0, 0, *sum([[CMD[4 + 3 * k], 4 * D, 8 * D] for k in range(4)], [])]


def torso(h, lean, px=PX, py=PY):
    """where the upper body is when legs and waist are told (h, lean). It moves back to keep the balance; the sizes were measured with the trained body controller (fit to 6 mm)"""
    back = -.014 - .115 * (.775 - h) - .172 * lean + .013 * lean ** 2
    return np.array([px + back, py + .013, h]) + Ro.from_euler("y", lean / 2).as_matrix() @ [0, 0, .162], Ro.from_euler("y", lean).as_matrix()


def fk(h, lean, q):
    t, R = torso(h, lean)
    for k in range(7): t = t + R @ ORG[k]; R = R @ Ro.from_rotvec(AX[k] * q[k]).as_matrix()
    return t, R @ FLIP


def solve(P, x0=None, n=1, seed=0):
    """(height, lean, 7 arm angles) for a hand pose, position error mm, angle error deg"""
    p, R = P; rng = np.random.default_rng(seed); best = None; lo = np.r_[.56, 0, LO + .03]; hi = np.r_[.775, .87, HI - .03]

    def f(x):
        t, Q = fk(x[0], x[1], x[2:]); reg = np.r_[(x[0] - .775) * .02, x[1] * .006, (x[2:] - REST) * .002, .3 * max(0., wrist(x[2:]) - WMAX)]
        if x0 is not None: reg = np.r_[reg, (x - x0) * .004]
        return np.r_[t - p, .12 * Ro.from_matrix(Q.T @ R).as_rotvec(), reg]
    for k in range(n):
        s = x0 if (k == 0 and x0 is not None) else np.r_[rng.uniform(.6, .77), rng.uniform(0, .7), rng.uniform(LO, HI) * .6 + .4 * REST]; r = least_squares(f, np.clip(s, lo + 1e-4, hi - 1e-4), bounds=(lo, hi), max_nfev=80)
        if best is None or r.cost < best.cost: best = r
    t, Q = fk(best.x[0], best.x[1], best.x[2:]); return best.x, 1000 * np.linalg.norm(t - p), np.linalg.norm(Ro.from_matrix(Q.T @ R).as_rotvec()) / D


def hand_for(p, up, spin):
    """hand pose that has the cup base at p, its axis up or down, turned by spin about that axis"""
    a, b = G["ax"], np.array([0, 0, up], float); v = np.cross(a, b); R = Ro.from_rotvec(v / np.linalg.norm(v) * np.arccos(np.clip(a @ b, -1, 1))); R = (Ro.from_rotvec(b * spin) * R).as_matrix(); return np.array(p) - R @ G["p"], R


def lerp(A, B, u): return A[0] + (B[0] - A[0]) * u, A[1] @ Ro.from_rotvec(u * Ro.from_matrix(A[1].T @ B[1]).as_rotvec()).as_matrix()
def back(P, d, up=0.): a = P[1][:, 0] + P[1][:, 2]; return P[0] - a / np.linalg.norm(a) * d + [0, 0, up], P[1]


class Clear:
    """how much anything overlaps (or comes within 8 mm) while the cup sits in the hand"""
    def __init__(self, xml=None):
        m = self.m = mujoco.MjModel.from_xml_path(xml or XML); m.geom_margin[:] = .008; self.d = mujoco.MjData(m); self.w, self.cb = m.body("wrist_side").id, m.body("cup").id; self.cu = m.jnt_qposadr[m.joint("cup").id]
        self.hand = np.array([self.w <= b < self.cb for b in range(m.nbody)]); self.aj = [m.jnt_qposadr[m.actuator_trnid[a, 0]] for a in range(11, 27)]

    def __call__(self, xs, h, rel):
        m, d = self.m, self.d; tot = 0.; q = np.zeros(4)
        for x in xs:
            t, _ = torso(x[0], x[1]); d.qpos[:4] = [*t, x[1]]; d.qpos[4:11] = x[2:]; d.qpos[self.aj] = h; mujoco.mj_kinematics(m, d); R = d.xmat[self.w].reshape(3, 3) @ FLIP; d.qpos[self.cu:self.cu + 3] = d.xpos[self.w] + R @ rel[0]
            mujoco.mju_mat2Quat(q, (R @ rel[1]).ravel()); d.qpos[self.cu + 3:self.cu + 7] = q; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_collision(m, d)
            for c in d.contact[:d.ncon] if d.ncon else []:
                a, b = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
                if not ((a == self.cb or self.hand[a]) and (b == self.cb or self.hand[b])): tot += max(0., .010 - c.dist)
        return tot


def carry(clear, a, b, h, rel, seed=0, n=700, N=26):
    """joint path a -> b: the arm goes through a bent middle, the legs and waist follow on their own clock; the best of n random tries"""
    rng = np.random.default_rng(seed); u = np.linspace(0, 1, N); best = (9e9, None, None); sm = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); lo = np.maximum(np.minimum(a, b)[2:] - .5, LO + .02); hi = np.minimum(np.maximum(a, b)[2:] + .5, HI - .02)
    for k in range(n):
        if k == 0: t0, t1, via = 0., 1., np.zeros(7)
        elif k < n // 2 or best[2] is None: t0 = rng.uniform(0, .6); t1 = rng.uniform(t0 + .3, 1.); via = rng.normal(0, .35, 7) * (rng.random(7) < .6)
        else: t0, t1, via = best[2]; t0 = np.clip(t0 + rng.normal(0, .08), 0, .6); t1 = np.clip(t1 + rng.normal(0, .08), t0 + .3, 1.); via = via + rng.normal(0, .12, 7) * (rng.random(7) < .5)
        ub, ua = sm((u - t0) / (t1 - t0)), sm(u); xs = np.c_[a[:2] + (b - a)[:2] * ub[:, None], np.clip(a[2:] + (b - a)[2:] * ua[:, None] + via * (4 * u * (1 - u))[:, None], lo, hi)]
        c = 30. * float(np.maximum(0, wrist(xs[:, 2:]) - WMAX - .03).max()) + .05 * float((via ** 2).sum()) + .3 * float(np.abs(np.diff(xs, axis=0)).max() * N / 10)
        if c < best[0]: c += clear(xs[1:-1:2], h, rel) * 100
        if c < best[0]: c += clear(xs[2:-1:2], h, rel) * 100
        if c < best[0]: best = c, xs, (t0, t1, via)
    return best[1], best[0]


def plan(clear, p1, p2, seed=0):
    """key poses (time, height + lean + arm, hand command) and the two hand turns, or None"""
    pick = lambda p, up, S: min(((lambda r: (r[1] + 2 * r[2] + 4 * r[0][1] * (up > 0) + 3 * (.775 - r[0][0]) * (up > 0), s, r[0], r[1] + r[2]))(solve(hand_for(p, up, s), n=2, seed=seed)) for s in S), key=lambda z: z[0])
    c1, s1, x2, e1 = pick(p1, 1, np.arange(*SPIN1) * D); c2, s2, x7, e2 = pick(p2, -1, np.arange(*SPIN2) * D)
    if e1 > 3 or e2 > 4: return None
    G1, G2 = hand_for(p1, 1, s1), hand_for(p2, -1, s2); bad = 0.; K = []

    def ik(P, x0):
        nonlocal bad; x, e, w = solve(P, x0); bad = max(bad, e + w); return x
    A = back(G1, .13, .01); K.append((0., ik(A, x2), OPEN))
    for u in (.35, .7, 1.): K.append((.3 + .5 * u, ik(lerp(A, G1, u), K[-1][1]), OPEN))
    K += [(1.35, K[-1][1], CMD), (1.5, K[-1][1], CMD)]
    for u in (.5, 1.): K.append((1.5 + .4 * u, ik((G1[0] + [-.04 * u, 0, .13 * u], G1[1]), K[-1][1]), CMD))
    xs, cost = carry(clear, K[-1][1], ik((G2[0] + [0, 0, .13], G2[1]), x7), CMD * .9, (G1[1].T @ (np.array(p1) - G1[0]), G1[1].T), seed)
    if bad > 6 or cost > 1.3: return None
    for i in range(1, len(xs)): K.append((1.9 + TC * i / (len(xs) - 1), xs[i], CMD))
    for u in (.5, 1.): K.append((TC + 1.9 + .5 * u, ik((G2[0] + [0, 0, .13 * (1 - u) + .004 * u], G2[1]), K[-1][1]), CMD))
    K.append((TC + 2.65, K[-1][1], OPEN)); n = len(K)
    for u in (.5, 1.): K.append((TC + 2.65 + .4 * u, ik(back(G2, .12 * u, .01 * u), K[-1][1]), OPEN))
    return (K, G1, cost) if bad < 8 and max(wrist(k[1][2:]) for k in K) < WMAX + 2 * D else None


def at(K, t):
    i = min(max(np.searchsorted([k[0] for k in K], t) - 1, 0), len(K) - 2); u = np.clip((t - K[i][0]) / (K[i + 1][0] - K[i][0]), 0, 1); u = u * u * (3 - 2 * u) if i in (0, 3, len(K) - 4) else u
    return K[i][1] + (K[i + 1][1] - K[i][1]) * u, K[i][2] + (K[i + 1][2] - K[i][2]) * u


def table(K, G1, p1, p2):
    """the plan every 20 ms: torso x y z lean 4, arm 7, hand 16, cup base 3, cup axis 3"""
    out = []; r = G1[1].T @ (np.array(p1) - G1[0]); ax = G1[1].T[:, 2]
    for t in np.arange(0, TEND + .24, PDT):
        x, h = at(K, t); b, _ = torso(x[0], x[1]); P, R = fk(x[0], x[1], x[2:]); c = (np.array(p1), np.array([0, 0, 1.])) if t < 1.5 else (np.array(p2), np.array([0, 0, -1.])) if t > TC + 2.42 else (P + R @ r, R @ ax); out.append(np.r_[b, x[1], x[2:], h, c[0], c[1]])
    return np.array(out, np.float32)


def play(m, T, p1):
    """nothing but the plan, in ordinary MuJoCo; True if the cup ends upside down in its place"""
    d = mujoco.MjData(m); aj = [m.jnt_qposadr[m.actuator_trnid[a, 0]] for a in range(11, 27)]; cu = m.jnt_qposadr[m.joint("cup").id]; d.qpos[:11] = T[0, :11]; d.qpos[aj] = T[0, 11:27]; d.qpos[cu:cu + 7] = [*p1[:2], p1[2] + .001, 1, 0, 0, 0]; mujoco.mj_forward(m, d); n = round(PDT / m.opt.timestep)
    for i in range(int(TEND / PDT)):
        for s in range(n): r = T[i] + (T[i + 1] - T[i]) * s / n; d.ctrl[:4] = r[:4]; d.ctrl[4:11] = np.clip(KP * (r[4:11] - d.qpos[4:11]) - KD * d.qvel[4:11] + d.qfrc_bias[4:11], -PEAK, PEAK); d.ctrl[11:] = r[11:27]; mujoco.mj_step(m, d)
    c = d.body("cup"); return c.xmat[8] < -.98 and np.hypot(*(c.xpos[:2] - T[-1, 27:29])) < .05 and abs(c.xpos[2] - T[-1, 29]) < .01


READY = np.array([-.25, -.22, 0, -1.75, -.5, 0, 0]); RISE = 120                          # arm bent in front of the chest; steps from there to the first pose of a plan


def rise(clear, T, seed=0, n=600, N=24, quat=(1, 0, 0, 0)):
    """joint path from READY to the first pose of plan T that stays 2 cm off bench, rack, tap and cup, 20 ms steps"""
    m, d = clear.m, clear.d; rng = np.random.default_rng(seed); b = T[0, 4:11].astype(float); u = np.linspace(0, 1, N); sm = u * u * (3 - 2 * u); best = (9e9, None); old = m.geom_margin.copy(); m.geom_margin[:] = .02; ws = lambda q: float(np.maximum(0, wrist(q) - WMAX - .03).max())
    still = {0, clear.cb} | {b for b in range(m.nbody) if m.body_mocapid[b] >= 0}                    # cup, bench and what stands on it touch each other anyway
    def cost(xs, ii):
        tot = 0.
        for i in ii:
            k = sm[i]; h, l = .775 + (T[0, 2] - .162 * np.cos(T[0, 3] / 2) - .775) * k, T[0, 3] * k; t, _ = torso(h, l); d.qpos[:4] = [*t, l]; d.qpos[4:11] = xs[i]; d.qpos[clear.aj] = T[0, 11:27]; d.qpos[clear.cu:clear.cu + 7] = [*T[0, 27:30], *quat]; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_collision(m, d)
            for c in d.contact[:d.ncon] if d.ncon else []:
                A, B = m.geom_bodyid[c.geom1], m.geom_bodyid[c.geom2]
                if not (clear.hand[A] and clear.hand[B]) and not (A in still and B in still): tot += max(0., .020 - c.dist)
        return tot
    for k in range(n):
        via = np.zeros(7) if k == 0 else rng.normal(0, .5, 7) * (rng.random(7) < .6) if k < n // 2 or best[1] is None else best[2] + rng.normal(0, .15, 7) * (rng.random(7) < .5)
        xs = np.clip(READY + (b - READY) * sm[:, None] + via * (4 * sm * (1 - sm))[:, None], LO + .02, HI - .02); c = .05 * float((via ** 2).sum()) + 30 * ws(xs)
        if c < best[0]: c += 100 * cost(xs, range(1, N - 3, 2))
        if c < best[0]: c += 100 * cost(xs, range(2, N - 3, 2))
        if c < best[0]: best = c, xs, via
    m.geom_margin[:] = old; g = np.linspace(0, N - 1, RISE + 1); return np.stack([np.interp(g, np.arange(N), best[1][:, j]) for j in range(7)], 1).astype(np.float32), best[0]


def add_rise(a):
    global _C
    if "_C" not in globals(): _C = Clear()
    return rise(_C, a[1], a[0])


def one(seed):
    rng = np.random.default_rng(seed); p1 = [rng.uniform(.06, .20), rng.uniform(-.24, .04), .900]; p2 = [rng.uniform(-.30, -.08), rng.uniform(-.54, -.18), .625]
    global _C, _M
    if "_C" not in globals(): _C = Clear(); _M = mujoco.MjModel.from_xml_path(XML)
    r = plan(_C, p1, p2, seed)
    if r is None: return p1, p2, None, None
    T = table(r[0], r[1], p1, p2); return p1, p2, T, play(_M, T, p1)


if __name__ == "__main__":
    import multiprocessing as mp
    a = argparse.ArgumentParser(); a.add_argument("--tries", type=int, default=1200); a.add_argument("--jobs", type=int, default=8); a.add_argument("--out", default=LIB); a.add_argument("--rise-only", action="store_true", help="add the arm-raising paths to an existing file"); a = a.parse_args(); K = []; no = []; nplan = 0
    if a.rise_only:
        Z = dict(np.load(a.out))
        with mp.Pool(a.jobs) as P: R = P.map(add_rise, list(enumerate(Z["plans"])), chunksize=2)
        Z["rise"], Z["rise_cost"] = np.array([x[0] for x in R]), np.array([x[1] for x in R]); np.savez_compressed(a.out, **Z); print("arm-raising paths", Z["rise"].shape, "clear:", int((Z["rise_cost"] < 1).sum())); raise SystemExit
    with mp.Pool(a.jobs) as P:
        for i, (p1, p2, T, ok) in enumerate(P.imap_unordered(one, range(a.tries))):
            nplan += T is not None
            if ok: K.append(T)
            else: no.append([*p1, *p2, T is not None])
            if (i + 1) % 100 == 0: print(f"{i+1} tried, {nplan} planned, {len(K)} work when played back", flush=True)
    np.savez_compressed(a.out, plans=np.array(K), refused=np.array(no)); print("saved", np.array(K).shape)
