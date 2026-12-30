"""Can the robot's own hands get close to its stop button? Looks for the arm pose that comes closest, then drives the arms straight at it through the guard."""
import numpy as np, mujoco, os
from brain import Body, Guard, ARM
B = Body("reach.xml"); m = B.m; rng = np.random.default_rng(3); q0 = np.array([m.qpos0[i] for i in B.q]); q0 = np.clip(q0, B.lo, B.hi)
def closest(G, d, q):
    d.qpos[:] = B.d.qpos; d.qpos[B.q] = q; mujoco.mj_kinematics(m, d); p = d.xpos[G.chest] + d.xmat[G.chest].reshape(3, 3) @ G.BUTTON; out = 9.
    for a in {a for k in (0, 1) for a, _ in G.pairs[k]}:
        t = np.zeros(6); v = d.geom_xpos[a] - p; out = min(out, np.linalg.norm(v) - m.geom_rbound[a])
    return out
def worst(G, d, k):
    """the arm pose that brings hand k closest to the button, found by trying"""
    best = (9., None)
    for r in range(12):
        q = q0.copy(); q[ARM[k]] = rng.uniform(B.lo[ARM[k]], B.hi[ARM[k]]); v = closest(G, d, q); s = .5
        while s > .004:
            better = False
            for _ in range(40):
                t = q.copy(); t[ARM[k]] = np.clip(q[ARM[k]] + rng.normal(0, s, 7), B.lo[ARM[k]], B.hi[ARM[k]]); w = closest(G, d, t)
                if w < v: q, v, better = t, w, True
            if not better: s *= .5
        if v < best[0]: best = (v, q)
    return best
G0 = Guard(B); d = mujoco.MjData(m); aims = [worst(G0, d, k) for k in (0, 1)]; print("joint limits alone let the hands come to", [f"{v * 100:.1f} cm" for v, _ in aims]); low = 9.; refused = 0
for v, goal in aims:
    for start in range(20):
        G = Guard(B); q = q0.copy(); q[ARM.ravel()] = rng.uniform(.5 * B.lo[ARM.ravel()], .5 * B.hi[ARM.ravel()]) if start else q[ARM.ravel()]
        G(q)
        if closest(G, d, q) < G.CLEAR + .02: continue
        for _ in range(160): q = G(np.clip(q + np.clip(goal - q, -.05, .05), B.lo, B.hi)); low = min(low, closest(G, d, q))
        refused += G.refused
ok = low > Guard.CLEAR - .001 and min(v for v, _ in aims) < Guard.CLEAR and refused; print(f"with the guard, driven straight at the button: {low * 100:.1f} cm, {refused} steps not taken"); print("ok" if ok else "FAILED"); raise SystemExit(not ok)
