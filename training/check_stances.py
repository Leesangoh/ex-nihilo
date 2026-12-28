#!/usr/bin/env python3
"""Can the motors hold this robot? Standing, squat, slow weight shift and one-leg stand, against the motor limits.

    python check_stances.py [--out results]

Each motion is a slow path of poses (feet, trunk and centre of mass given, leg angles solved). A balance controller
that knows the true state follows it in MuJoCo with the motor torque-speed limit switched on. The table gives, per joint,
the largest torque (against the 3 s limit), the largest 10 s root-mean-square (against the 10 s limit) and the
root-mean-square while holding (against the continuous limit).
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mujoco, numpy as np
from walk.robot import Robot, XML

R = Robot(); m = mujoco.MjModel.from_xml_path(XML); d = mujoco.MjData(m); DT = m.opt.timestep; W = m.body_subtreemass[1] * 9.81
LEG = np.array([R.ix[f"{s}_{j}"] for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")])
sid = [m.site(s + "_sole").id for s in ("left", "right")]
torso = m.body("waist_pitch").id


def rotvec(Ra, Rb):
    """rotation from Ra to Rb, world axes"""
    q = np.zeros(4); mujoco.mju_mat2Quat(q, (Rb @ Ra.T).ravel()); w = np.zeros(3); mujoco.mju_quat2Vel(w, q, 1); return w


def jac_site(i):
    a, b = np.zeros((3, m.nv)), np.zeros((3, m.nv)); mujoco.mj_jacSite(m, d, a, b, i); return np.vstack([a, b])


def ik(q, feet, com, height, lean=0., side=0.):
    """feet: two sole positions (kept flat, pointing ahead); com: xy; height: pelvis z"""
    q = q.copy(); free = np.r_[0:6, 6 + LEG]
    Rt = np.array([[np.cos(lean), 0, np.sin(lean)], [0, 1, 0], [-np.sin(lean), 0, np.cos(lean)]]) @ np.array([[1, 0, 0], [0, np.cos(side), np.sin(side)], [0, -np.sin(side), np.cos(side)]])   # side > 0 leans to the left
    for _ in range(60):
        d.qpos[:] = q; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d)
        e, A = [], []
        for i in (0, 1):
            Rs = d.site_xmat[sid[i]].reshape(3, 3); e += [feet[i] - d.site_xpos[sid[i]], rotvec(Rs, np.eye(3))]; A.append(jac_site(sid[i]))
        Rp = d.xmat[1].reshape(3, 3); a, b = np.zeros((3, m.nv)), np.zeros((3, m.nv)); mujoco.mj_jacBody(m, d, a, b, 1)
        e.append(rotvec(Rp, Rt)); A.append(b)
        c = np.zeros((3, m.nv)); mujoco.mj_jacSubtreeCom(m, d, c, 1)
        e += [np.r_[com - d.subtree_com[1][:2], height - d.qpos[2]]]; A.append(np.vstack([c[:2], a[2:3]]))
        e = np.concatenate(e); A = np.vstack(A)[:, free]
        if np.abs(e).max() < 1e-6: break
        dq = np.zeros(m.nv); dq[free] = np.linalg.lstsq(A.T @ A + 1e-8 * np.eye(len(free)), A.T @ e, rcond=None)[0]
        dq *= min(1, .2 / (np.abs(dq).max() + 1e-9)); mujoco.mj_integratePos(m, q, dq, 1)
        q[7:] = np.clip(q[7:], R.lo, R.hi)
    return q, np.abs(e).max()


def balance_torque(on, acc, ang):
    """joint torques that carry the weight and give the body the asked push (acc, N; ang, Nm about the centre of mass)"""
    F = np.r_[acc + np.array([0, 0, W]), ang]; com = d.subtree_com[1]; G, wt = [], []
    for i in (0, 1):
        r = d.site_xpos[sid[i]] - com; S = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        G.append(np.block([[np.eye(3), np.zeros((3, 3))], [S, np.eye(3)]])); u = max(on[i], 1e-3)
        wt += [u] * 3 + [u * .035, u * .08, u * .03]          # moments cost more: sole is 0.045 m by 0.117 m half size
    G = np.hstack(G); w2 = np.array(wt) ** 2; f = w2 * (G.T @ np.linalg.solve(G @ (w2[:, None] * G.T) + 1e-9 * np.eye(6), F))
    tau = d.qfrc_bias.copy()
    for i in (0, 1): tau -= jac_site(sid[i]).T @ f[6 * i:6 * i + 6]
    return tau[6:], f


def run(name, keys, hold, record=None):
    """keys: list of (time s, qref, (left load 0..1, right load 0..1)); hold: (t0, t1) window for the continuous comparison"""
    T = keys[-1][0]; t = np.array([k[0] for k in keys]); Q = np.array([k[1] for k in keys]); C = np.array([k[2] for k in keys], float)
    mujoco.mj_resetData(m, d); d.qpos[:] = Q[0]; mujoco.mj_forward(m, d); n = int(T / DT); tau_log = np.zeros((n, R.n)); tilt = 0; ok = True; satur = np.zeros(R.n)
    comref = []
    for q in Q:
        dd = mujoco.MjData(m); dd.qpos[:] = q; mujoco.mj_kinematics(m, dd); mujoco.mj_comPos(m, dd); comref.append(dd.subtree_com[1].copy())
    comref = np.array(comref); Rt0 = np.eye(3); drift = 0; frames = []
    for k in range(n):
        tt = k * DT; i = min(np.searchsorted(t, tt, "right") - 1, len(t) - 2); s = (tt - t[i]) / (t[i + 1] - t[i]); s = s * s * (3 - 2 * s)
        q = Q[i] + s * (Q[i + 1] - Q[i]); on = C[i] + s * (C[i + 1] - C[i]); cr = comref[i] + s * (comref[i + 1] - comref[i])
        mujoco.mj_forward(m, d); mujoco.mj_subtreeVel(m, d)
        foot0 = d.site_xpos[sid]; ec = cr - d.subtree_com[1]
        push = 56 * (np.array([40, 40, 40]) * ec - np.array([12, 12, 12]) * d.subtree_linvel[1])
        qp = q[3:7] / np.linalg.norm(q[3:7]); Rr = np.zeros(9); mujoco.mju_quat2Mat(Rr, qp)
        Rp = d.xmat[1].reshape(3, 3); ang = 250 * rotvec(Rp, Rr.reshape(3, 3)) - 30 * (Rp @ d.qvel[3:6])
        ff, f = balance_torque(on, push, ang)
        tau = ff + .5 * R.kp * (q[7:] - d.qpos[7:]) - .5 * R.kd * d.qvel[6:]
        lim = R.torque_limit(tau, d.qvel[6:]); satur += np.abs(tau) > lim; tau = np.clip(tau, -lim, lim)
        d.ctrl[:] = tau - R.friction * np.tanh(d.qvel[6:] / R.vs); tau_log[k] = tau; mujoco.mj_step(m, d)
        drift = max(drift, np.abs(ec[:2]).max())
        if record and k % 8 == 0: record.update_scene(d, "side"); frames.append(record.render().copy())
        if d.qpos[2] < .3 or d.xmat[1][8] < .5: ok = False; tau_log = tau_log[:k + 1]; break
    peak = np.abs(tau_log).max(0); c = np.cumsum(np.vstack([np.zeros(R.n), tau_log ** 2]), 0); w = min(len(tau_log), int(10 / DT))
    ten = np.sqrt(((c[w:] - c[:-w]) / w).max(0)); a, b = int(hold[0] / DT), int(hold[1] / DT); h = np.sqrt((tau_log[a:b] ** 2).mean(0)) if ok else np.full(R.n, np.nan)
    print(f"\n== {name}: {'stayed up' if ok else 'FELL at %.1f s' % (k*DT)} for {k*DT:.1f} s, centre of mass off its path by at most {drift*1000:.0f} mm, height {d.qpos[2]:.2f} m, clipped steps {int(satur.sum())}")
    print(f"{'joint':20s}{'peak/3s':>14s}{'10s rms/10s':>16s}{'hold/cont':>16s}")
    rows = {}
    for i in range(R.n):
        rows[R.names[i]] = [float(x) for x in (peak[i], R.peak[i], ten[i], R.ten_s[i], h[i], R.cont[i])]
    seen = set()
    for i in np.argsort(-np.maximum.reduce([peak / R.peak, ten / R.ten_s, np.nan_to_num(h) / R.cont])):
        base = R.names[i].replace("left_", "").replace("right_", "")
        if base in seen or len(seen) >= 8: continue
        seen.add(base); f = lambda x, y: f"{x:.0f}/{y:.0f}{' OVER' if x > y else ''}"
        print(f"{R.names[i]:20s}{f(peak[i],R.peak[i]):>14s}{f(ten[i],R.ten_s[i]):>16s}{f(h[i],R.cont[i]):>16s}")
    return dict(name=name, ok=bool(ok), seconds=float(k * DT), com_error_m=float(drift), clipped_steps=int(satur.sum()), joints=rows), frames


def main():
    a = argparse.ArgumentParser(); a.add_argument("--out", default="results"); a.add_argument("--video"); a = a.parse_args(); os.makedirs(a.out, exist_ok=True)
    ren = mujoco.Renderer(m, 540, 720) if a.video else None
    q = np.zeros(m.nq); q[2] = .8; q[3] = 1; q[7:] = R.q0; F = [np.array([0., .1, 0]), np.array([0., -.1, 0])]
    def P(cy=0., h=.78, lean=0., lift=0., side=0., q0=q):              # centre of mass over the middle of the soles, or cy to the left
        r, e = ik(q0, [F[0], F[1] + np.array([0, 0, lift])], np.array([0, cy]), h, lean, side)
        return r, e
    def pose(**k):
        r, e = P(**k)
        if e > 2e-3: print(f"  pose not reached: error {e:.4f} {[(a, b) for a, b in k.items() if a != 'q0']}")
        return r
    dd = mujoco.MjData(m); dd.qpos[:] = q; mujoco.mj_forward(m, dd)
    print("standing pose, arms 15 degrees out: body contacts", [tuple(m.geom(g).name for g in c.geom) for c in dd.contact if m.geom("floor").id not in c.geom])
    B, Lf = (1, 1), (1, 0); out = []; frames = []
    s = pose(); go = lambda *x: (lambda r: (out.append(r[0]), frames.extend(r[1])))(run(*x, record=ren))
    go("standing 12 s", [(0, s, B), (12, s, B)], (2, 12))
    qq, down, lean = s, [], 0.                                 # go down in steps; take the smallest forward lean that works
    for h in np.arange(.76, .47, -.02):
        for l in np.arange(lean, .9, .04):
            z, e = P(h=h, lean=l, q0=qq)
            if e < 1e-3: break
        else: break
        qq, lean = z, l; down.append(z)
    K = [(0, s, B), (1, s, B)]; n = len(down)
    for i, z in enumerate(down): K.append((1 + 4 * (i + 1) / n, z, B))
    K.append((15, down[-1], B))
    for i, z in enumerate(down[::-1][1:] + [s]): K.append((15 + 4 * (i + 1) / n, z, B))
    K.append((21, s, B)); print("\ndeepest balanced squat: pelvis %.2f m, trunk lean %.0f deg," % (down[-1][2], np.rad2deg(lean)), "knee %.0f, hip pitch %.0f, ankle %.0f deg" % tuple(np.rad2deg(down[-1][7 + R.ix[j]]) for j in ("left_knee", "left_hip_pitch", "left_ankle_pitch")))
    go("deepest squat, 4 s down, 10 s held, 4 s up", K, (5, 15))
    l, r = pose(cy=.07), pose(cy=-.07); go("slow weight shift, 70 mm to each side, 4 s per side", [(0, s, B), (1, s, B), (3, l, B), (4, l, B), (8, r, B), (9, r, B), (13, l, B), (14, l, B), (16, s, B), (17, s, B)], (4, 14))
    lim = np.rad2deg(R.lo[R.ix["left_hip_roll"]])
    for deg in (0, 5, 10):                                      # trunk leaning over the standing leg by this much
        a0, e0 = P(cy=.1, h=.77, side=np.deg2rad(deg)); u1, _ = P(cy=.1, h=.77, lift=.05, side=np.deg2rad(deg), q0=a0); up, e1 = P(cy=.1, h=.77, lift=.10, side=np.deg2rad(deg), q0=u1)
        roll = np.rad2deg(up[7 + R.ix["left_hip_roll"]]); print(f"\none-leg pose, trunk leaning {deg} deg: left hip roll {roll:.1f} deg (limit {lim:.0f}), pose error {max(e0, e1)*1000:.1f} mm")
        if max(e0, e1) > 2e-3: print("  this pose needs more inward hip roll than the joint has, so it is skipped"); continue
        go(f"one-leg stand on the left foot, trunk leaning {deg} deg, 12 s held", [(0, s, B), (1, s, B), (4, a0, (1, .02)), (5, a0, Lf), (5.75, u1, Lf), (6.5, up, Lf), (18.5, up, Lf)], (6.5, 18.5))
    json.dump(out, open(os.path.join(a.out, "stances.json"), "w"), indent=1)
    if a.video:
        import imageio.v2 as iio
        iio.mimwrite(a.video, frames, fps=25, codec="libx264", quality=7, macro_block_size=4)


if __name__ == "__main__":
    main()
