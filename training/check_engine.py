#!/usr/bin/env python3
"""Does the GPU engine move the robot like ordinary MuJoCo does? Same start, same motor springs, 0.3 s, then compare.

    python check_engine.py [--device cpu] [--worlds 16]
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mujoco, numpy as np, torch
from walk.robot import Robot, XML
from walk.sim import WarpSim, sample_models

a = argparse.ArgumentParser(); a.add_argument("--device"); a.add_argument("--worlds", type=int, default=16); a = a.parse_args()
dev = torch.device(a.device or ("cuda:0" if torch.cuda.is_available() else sys.exit("STOP: no CUDA card seen; use --device cpu"))); R = Robot(); n = a.worlds
m = mujoco.MjModel.from_xml_path(XML); P = sample_models(m, n, np.random.default_rng(0), 0.); s = WarpSim(XML, n, dev, P); rng = np.random.default_rng(1); f = lambda x: torch.as_tensor(x, dtype=torch.float32, device=dev)
q = np.zeros((n, m.nq)); q[:, 2] = .80; q[:, 3] = 1; q[:, 7:] = R.q0 + rng.uniform(-.05, .05, (n, R.n)); v = rng.uniform(-.2, .2, (n, m.nv)); s.set_state(torch.arange(n, device=dev), f(q), f(v)); D = []
for i in range(n): d = mujoco.MjData(m); d.qpos[:] = q[i]; d.qvel[:] = v[i]; D.append(d)
kp, kd, q0 = f(R.kp), f(R.kd), f(R.q0)
for k in range(60):
    s.step(kp * (q0 - s.qpos[:, 7:]) - kd * s.qvel[:, 6:])
    for d in D: d.ctrl[:] = R.kp * (R.q0 - d.qpos[7:]) - R.kd * d.qvel[6:]; mujoco.mj_step(m, d)
A = s.qpos.cpu().numpy(); B = np.array([d.qpos for d in D]); j, h = np.abs(A[:, 7:] - B[:, 7:]).max(), np.abs(A[:, :3] - B[:, :3]).max(); t = s.sens[:, 6].cpu().numpy(); u = np.array([d.sensordata[6] for d in D])
print(f"engine check on {dev}, {n} robots, 0.3 s: joints differ by at most {np.rad2deg(j):.2f} deg, position by {h*1000:.2f} mm, left foot load {t.mean():.0f} N against {u.mean():.0f} N, step recorded as a graph: {s.graph is not None}")
if not (j < .035 and h < .01): sys.exit("STOP: the two engines disagree, do not train on this")
print("ENGINE OK")
