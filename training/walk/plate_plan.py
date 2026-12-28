"""Reference motions for the second job: take a plate out of the draining stand on the counter and stand it in a slot of the lower dishwasher rack.

    python -m walk.plate_plan --tries 2400 --jobs 44        writes robot/plate_plans.npz

The planner parts are those of the cup job. New here: the plate turns a little in the hand once it hangs free, so every plan is played once,
the plate's real place in the hand is measured, and the placing pose is worked out again from that. A plan is kept only if the plate ends
upright in a slot when the plan is played back with nothing disturbed. The two grips come from a search (robot/plate_grips.json).
"""
import argparse, json, os
import mujoco, numpy as np
from scipy.spatial.transform import Rotation as Ro
from walk import cup_plan as C
from walk.robot import ROOT

XML, LIB, D, PDT = os.path.join(ROOT, "plate.xml"), os.environ.get("PLATE_LIB", os.path.join(ROOT, "plate_plans.npz")), np.pi / 180, .02
A1, Z1, STO = np.array([0, -.971, .241]), 1.0252, -.0311        # how a plate rests in the stand: axis, height of its middle, sideways from the stand's middle
AXR, ZR, XR, SLOT = np.array([0, -.979, .204]), .3054, -.155, (-.2845, -.3265, -.3685)      # and in the rack
LIFT, TC = .13, 1.9; T_G, T_T, T_SQ, T_H, T_UP = .8, 1.1, 1.3, 1.5, 2.0; T_D = T_UP + TC; T_S = T_D + .7; T_REL = T_S + .25; T_O = T_REL + .35; T_B = T_O + .5; TEND = T_B + .2
_m = mujoco.MjModel.from_xml_path(XML); HR = np.array([_m.jnt_range[_m.actuator_trnid[a, 0]] for a in range(11, 27)]); AJ = [_m.jnt_qposadr[_m.actuator_trnid[a, 0]] for a in range(11, 27)]; CU = int(_m.jnt_qposadr[_m.joint("cup").id])


def grips():
    out = []
    for x in json.load(open(os.path.join(ROOT, "plate_grips.json"))):
        x = np.array(x); ax = np.array([1, x[3], x[4]]); ax /= np.linalg.norm(ax); r = -(x[:3] - ax * (ax @ x[:3])); t = np.clip(x[5:21], HR[:, 0], HR[:, 1])
        o = t.copy(); o[0] -= x[37]; o[1] -= x[38]; o[2:4] -= .5 * abs(x[38]); o[5::3] -= x[39]; o[6::3] -= x[39]; out.append(dict(p=x[:3], ax=ax, t=t, cmd=t + x[21:37], op=np.clip(o, HR[:, 0], HR[:, 1]), back=r / np.linalg.norm(r)))
    return out


GR = grips()


def hand_for(p, axis, g, spin):
    """hand pose that has the held plate's middle at p and its axis along `axis`, turned by spin about that axis"""
    a, b = g["ax"], np.array(axis, float); b = b / np.linalg.norm(b); v = np.cross(a, b); n = np.linalg.norm(v); c = np.clip(a @ b, -1, 1); R = Ro.from_rotvec(v / n * np.arccos(c)) if n > 1e-6 else Ro.from_rotvec([0, 0, 0] if c > 0 else [np.pi, 0, 0])
    R = (Ro.from_rotvec(b * spin) * R).as_matrix(); return np.array(p) - R @ g["p"], R


def plate_R(ax): z = np.array(ax, float) / np.linalg.norm(ax); x = np.array([1., 0, 0]); x -= z * (x @ z); x /= np.linalg.norm(x); return np.c_[x, np.cross(z, x), z]
def quat(ax): q = np.zeros(4); mujoco.mju_mat2Quat(q, plate_R(ax).ravel()); return q
def bend(P, d, g): return P[0] + P[1] @ g["back"] * d, P[1]


def pick(p, ax, g, S, seed):
    R = []
    for s in S: P = hand_for(p, ax, g, s); x, e, a = C.solve(P, n=2, seed=seed); R.append((e + 4 * a + 4 * x[1] + 3 * (.775 - x[0]), s, x, e + a, P))
    return min(R, key=lambda r: r[0])


def plan(clear, p1, p2, gi, seed=0, held=None):
    """held: (middle, axis, turn) of the plate in the hand on arrival, measured in an earlier run. Returns key poses or None"""
    g = GR[gi]; c1, s1, x2, e1, G1 = pick(p1, A1, g, np.arange(0, 360, 20) * D, seed); gh = g if held is None else dict(p=held[0], ax=held[1]); c2, s2, x7, e2, G2 = pick(p2, AXR, gh, np.arange(0, 360, 20) * D if held is None else held[2] + np.arange(-30, 31, 10) * D, seed)
    if e1 > 1.5 or e2 > 2.5: return None
    bad = 0.; K = []; cmd, op = g["cmd"], g["op"]

    def ik(P, x0):
        nonlocal bad; x, e, w = C.solve(P, x0); bad = max(bad, e + 3 * w); return x
    K.append((0., ik(bend(G1, .11, g), x2), op))
    for u in (.35, .7, 1.): K.append((.25 + .55 * u, ik(bend(G1, .11 * (1 - u), g), K[-1][1]), op))
    K += [(T_T, K[-1][1], g["t"]), (T_SQ, K[-1][1], cmd), (T_H, K[-1][1], cmd)]
    for u in (.5, 1.): K.append((T_H + (T_UP - T_H) * u, ik((G1[0] + [0, 0, LIFT * u], G1[1]), K[-1][1]), cmd))
    xs, cost = C.carry(clear, K[-1][1], ik((G2[0] + [0, 0, LIFT], G2[1]), x7), cmd, (G1[1].T @ (np.array(p1) - G1[0]), G1[1].T @ plate_R(A1)), seed)
    if bad > 6 or cost > 1.5: return None
    for i in range(1, len(xs)): K.append((T_UP + TC * i / (len(xs) - 1), xs[i], cmd))
    for u in (.33, .67, 1.): K.append((T_D + (T_S - T_D) * u, ik((G2[0] + [0, 0, LIFT * (1 - u) + .004 * u], G2[1]), K[-1][1]), cmd))
    K += [(T_REL, K[-1][1], cmd), (T_O, K[-1][1], op)]
    for u in (.5, 1.): K.append((T_O + (T_B - T_O) * u, ik(bend(G2, .12 * u, g), K[-1][1]), op))
    return (K, G1, s2) if bad < 8 and max(C.wrist(k[1][2:]) for k in K) < C.WMAX + 2 * D else None


def table(K, G1, p1, p2):
    """every 20 ms: torso x y z lean 4, arm 7, hand 16, plate middle 3, plate axis 3"""
    out = []; r = G1[1].T @ (np.array(p1) - G1[0]); ax = G1[1].T @ A1; ts = [k[0] for k in K]; still = {0, 3, 4, 5, len(K) - 4, len(K) - 3}
    for t in np.arange(0, TEND + .24, PDT):
        i = min(max(np.searchsorted(ts, t) - 1, 0), len(K) - 2); u = np.clip((t - ts[i]) / (ts[i + 1] - ts[i]), 0, 1); u = u * u * (3 - 2 * u) if i in still else u; x = K[i][1] + (K[i + 1][1] - K[i][1]) * u; h = K[i][2] + (K[i + 1][2] - K[i][2]) * u
        b, _ = C.torso(x[0], x[1]); P, R = C.fk(x[0], x[1], x[2:]); c = (np.array(p1), A1) if t < T_H else (np.array(p2), AXR) if t > T_REL else (P + R @ r, R @ ax); out.append(np.r_[b, x[1], x[2:], h, c[0], c[1]])
    return np.array(out, np.float32)


def stands(pos, ax, speed=0.): return bool(abs(ax[1]) > .88 and abs(ax[0]) < .10 and abs(pos[0] - XR) < .03 and abs(pos[2] - .30) < .02 and -.42 < pos[1] < -.24 and speed < .25)      # upright in a slot, at rest


def play(m, T, p1):
    """nothing but the plan, in ordinary MuJoCo: joint states every 20 ms and whether the plate stands in a slot at the end"""
    d = mujoco.MjData(m); d.mocap_pos[0] = [p1[0], p1[1] + STO, .9]; d.qpos[:11] = T[0, :11]; d.qpos[AJ] = T[0, 11:27]; d.qpos[CU:CU + 7] = [*p1, *quat(A1)]; mujoco.mj_forward(m, d); n = round(PDT / m.opt.timestep); rec = []
    for i in range(len(T) - 2):
        for s in range(n): r = T[i] + (T[i + 1] - T[i]) * s / n; d.ctrl[:4] = r[:4]; d.ctrl[4:11] = np.clip(C.KP * (r[4:11] - d.qpos[4:11]) - C.KD * d.qvel[4:11] + d.qfrc_bias[4:11], -C.PEAK, C.PEAK); d.ctrl[11:] = r[11:27]; mujoco.mj_step(m, d)
        rec.append(d.qpos.copy())
    b = d.body("cup"); return stands(b.xpos, b.xmat.reshape(3, 3)[:, 2], np.abs(d.qvel[-6:-3]).max()), rec


def slow(T):
    """the same motion with more time where the whole body has to follow: carrying 1.5 times, a stop of 0.3 s over the slot, going in 1.6 times slower"""
    knots = [(0, 0), (T_UP, T_UP)]; t = T_UP + TC * 1.5; knots += [(t, T_D), (t + .3, T_D)]; t += .3 + (T_S - T_D) * 1.6; knots += [(t, T_S), (t + (len(T) - 1) * PDT - T_S, (len(T) - 1) * PDT)]; k = np.array(knots)
    s = np.interp(np.arange(0, k[-1, 0] + 1e-6, PDT), k[:, 0], k[:, 1]) / PDT; i = np.clip(s.astype(int), 0, len(T) - 2); u = (s - i)[:, None]; X = T[i] * (1 - u) + T[i + 1] * u; X[:, 30:33] /= np.linalg.norm(X[:, 30:33], axis=1, keepdims=True); return X.astype(np.float32)


def keep(T):
    """wrist at least 6 degrees inside what its rods can reach, plate leaning back in its slot, not turned: outside of this the trained robot fails twice as often"""
    return bool(C.wrist(T[:, 4:11]).max() < 56 * D and T[-1, 32] > .1 and abs(T[-1, 30]) < .1)


def one(seed):
    """one random try; returns (plan table, arm-raising path, its cost) or None"""
    global _C, _M
    if "_C" not in globals(): _C = C.Clear(XML); _M = mujoco.MjModel.from_xml_path(XML)
    r = np.random.default_rng(seed); p1 = [r.uniform(.12, .18), r.uniform(-.24, .04), Z1]; p2 = [XR, SLOT[r.integers(3)], ZR]; gi = int(r.integers(len(GR))); _C.d.mocap_pos[0] = [p1[0], p1[1] + STO, .9]; K = plan(_C, p1, p2, gi, seed); rot = np.zeros(9)
    for _ in range(3):
        if K is None: return None
        T = table(K[0], K[1], p1, p2); ok, rec = play(_M, T, p1)
        if ok: break
        i = int((T_D + .55) / PDT); q = rec[i][CU:CU + 7]
        if np.linalg.norm(q[:3] - T[i, 27:30]) > .12: return None                       # dropped
        P, R = C.fk(T[i, 2] - .162 * np.cos(T[i, 3] / 2), T[i, 3], T[i, 4:11]); mujoco.mju_quat2Mat(rot, q[3:]); K = plan(_C, p1, p2, gi, seed, (R.T @ (q[:3] - P), R.T @ rot.reshape(3, 3)[:, 2], K[2]))
    else: return None
    for i in range(len(rec)): mujoco.mju_quat2Mat(rot, rec[i][CU + 3:CU + 7]); T[i + 1, 27:33] = np.r_[rec[i][CU:CU + 3], rot[[2, 5, 8]]]      # the way the plate really took
    T[len(rec) + 1:, 27:33] = T[len(rec), 27:33]; e, c = C.rise(_C, T, seed, quat=quat(A1)); return T, e, c


if __name__ == "__main__":
    import multiprocessing as mp
    a = argparse.ArgumentParser(); a.add_argument("--tries", type=int, default=2400); a.add_argument("--jobs", type=int, default=8); a.add_argument("--first", type=int, default=0); a.add_argument("--out", default=LIB); a = a.parse_args(); K = []
    with mp.Pool(a.jobs) as P:
        for i, r in enumerate(P.imap_unordered(one, range(a.first, a.first + a.tries))):
            if r is not None and r[2] < 1 and keep(r[0]): K.append(r)
            if (i + 1) % 100 == 0: print(f"{i+1} tried, {len(K)} work when played back", flush=True)
    np.savez_compressed(a.out, plans=np.array([slow(k[0]) for k in K]), rise=np.array([k[1] for k in K]), rise_cost=np.array([k[2] for k in K])); print("saved", len(K))
