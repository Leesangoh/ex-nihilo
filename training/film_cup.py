#!/usr/bin/env python3
"""Record robots that do one kitchen job with both trained controllers, for the film: every link, every finger link and the cup, 30 pictures a second."""
import argparse, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from whole_cup import *


def rec(x):
    global W
    if "W" not in globals(): W = Whole(x[0], x[1], x[5])
    r = W.run(x[2], x[3], .5, .012, True, tail=x[4]); m = W.m; d = mujoco.MjData(m); L = [m.body(i).name for i in range(1, m.nbody)]; F = []
    if not r["ok"]: return x[2], None, L, None
    P = r["path"]; T = np.arange(0, len(P) - 1, 50 / 30)
    for t in T:
        i = int(t); u = t - i; q = P[i] * (1 - u) + P[i + 1] * u
        for a in (3, W.cq + 3): q[a:a + 4] /= np.linalg.norm(q[a:a + 4])
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); F.append(np.c_[d.xpos[1:], d.xquat[1:]])
    return x[2], np.array(F, np.float32), L, W.plans[x[2]][0, 27:30].tolist() + W.plans[x[2]][-1, 27:30].tolist()


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--body", required=True); p.add_argument("--cup", required=True); p.add_argument("--job", default="cup"); p.add_argument("--n", type=int, default=30); p.add_argument("--jobs", type=int, default=2); p.add_argument("--out", default="cup_motion"); a = p.parse_args(); n = len(np.load(JOBS[a.job]["lib"])["plans"]); pick = np.random.default_rng(8).permutation(n)[:int(a.n * 1.6) + 4]; good = []
    with mp.get_context("spawn").Pool(a.jobs) as P:
        for k, F, L, s in P.imap(rec, [(a.body, a.cup, int(k), i, 60, a.job) for i, k in enumerate(pick)]):
            if F is not None: good.append((k, F, s))
            if len(good) == a.n: break
    # fingers at rest, seen from the wrist link, for robots recorded without fingers
    m = mujoco.MjModel.from_xml_path(JOBS["cup"]["part"]); d = mujoco.MjData(m); w = m.body("wrist_side").id; rest = {}
    for j in range(m.njnt):
        if m.jnt_bodyid[j] >= m.body("hand").id and m.joint(j).name != "cup": n = m.joint(j).name; d.qpos[m.jnt_qposadr[j]] = np.deg2rad(dict(t_opp=41, t_flex=52, t_mcp=6, t_ip=6).get(n, {"abd": 0, "mcp": 17, "pip": 18, "dip": 10}.get(n.split("_")[-1], 0)))
    mujoco.mj_kinematics(m, d); Rw = d.xmat[w].reshape(3, 3)
    for b in range(m.body("hand").id + 1, m.nbody):
        if m.body(b).name != "cup": X = np.eye(4); X[:3, :3] = Rw.T @ d.xmat[b].reshape(3, 3); X[:3, 3] = Rw.T @ (d.xpos[b] - d.xpos[w]); rest["rh_" + m.body(b).name] = X.tolist()
    np.stack([g[1] for g in good]).tofile(a.out + ".bin"); json.dump(dict(fps=30, frames=len(good[0][1]), links=L, robots=len(good), plans=[g[0] for g in good], cups=[g[2] for g in good], origin=[PX, PY], rest=rest), open(a.out + ".json", "w")); print(len(good), "robots,", len(good[0][1]), "pictures each, tried", len(pick))
