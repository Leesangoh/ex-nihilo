#!/usr/bin/env python3
"""Score the whole-body controller on ordinary MuJoCo (not the engine it was trained on), many trials in parallel processes.

    python eval_body.py --ckpt runs/body1/latest.pt --trials 64 --procs 24 --out eval.json --video body.mp4
Conditions of every trial are random: mass, friction, motor strength, sensor noise and offsets, late sensors and motors, kicks up to 0.6 m/s,
and 0 to 1.5 kg in each hand. --mild takes most of that away. A trial passes only if the robot stays up AND does what was asked.
"""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multiprocessing as mp
import mujoco, numpy as np, torch
from walk.body import ARM_HI, ARM_LO, ARM_SPEED, ArmWeight, BodyRobot, H0, XML2, base_pose
from walk.cfg import Cfg

DT, SUB, PDT = .005, 4, .02
# name, speed x y turn, height, lean, arms (hang / move / reach = straight out in front), thing in the way
CASES = [("stand", 0, 0, 0, H0, 0, "hang", 0), ("stand, arms move", 0, 0, 0, H0, 0, "move", 0), ("stand, arms straight out", 0, 0, 0, H0, 0, "reach", 0), ("squat 0.62 m, arms move", 0, 0, 0, .62, .3, "move", 0), ("lean 45 deg, arms out", 0, 0, 0, .70, .785, "reach", 0), ("deep reach 0.56 m, 50 deg", 0, 0, 0, .56, .87, "reach", 0),
         ("walk 0.6", .6, 0, 0, H0, 0, "hang", 0), ("walk 0.6, arms move", .6, 0, 0, H0, 0, "move", 0), ("walk 1.0", 1., 0, 0, H0, 0, "hang", 0), ("back 0.3", -.3, 0, 0, H0, 0, "hang", 0), ("sideways 0.25", 0, .25, 0, H0, 0, "hang", 0), ("turn 0.6", 0, 0, .6, H0, 0, "hang", 0),
         ("3 cm plate, walk 0.5", .5, 0, 0, H0, 0, "hang", 2), ("open door, walk 0.5", .5, 0, 0, H0, 0, "hang", 1)]


class Bot:
    def __init__(self, ck, mild, seed):
        self.cfg = Cfg().update(ck["cfg"]); self.R = R = BodyRobot(); self.m = mujoco.MjModel.from_xml_path(XML2); self.seed = seed; self.mild = mild; n = ck["net"]; self.mu, self.iv = n["no.mean"].numpy(), 1 / np.sqrt(n["no.var"].numpy() + 1e-4)
        ks = sorted({int(k.split(".")[1]) for k in n if k.startswith("pi.")}); self.L = [(n[f"pi.{k}.weight"].numpy(), n[f"pi.{k}.bias"].numpy()) for k in ks]; self.weigh = ArmWeight(self.m, R, "cpu"); self.seen = [i for i, a in enumerate(R.names) if "neck" not in a]
        s = R.arm_sign; self.alo = np.array([ARM_LO, np.where(s > 0, ARM_LO, -np.array(ARM_HI))]); self.ahi = np.array([ARM_HI, np.where(s > 0, ARM_HI, -np.array(ARM_LO))]); self.base = {k: getattr(self.m, k).copy() for k in ("body_mass", "body_ipos", "body_inertia", "dof_armature", "geom_friction")}

    def pi(self, o):
        x = np.clip((o - self.mu) * self.iv, -8, 8)
        for i, (W, b) in enumerate(self.L): x = W @ x + b; x = x if i == len(self.L) - 1 else np.where(x > 0, x, np.expm1(np.minimum(x, 0)))
        return np.clip(x, -6, 6)

    def run(self, case, trial, seconds, keep=False):
        name, vx, vy, wz, h, lean, arms, prop = case; m, R, c = self.m, self.R, self.cfg; r = np.random.default_rng([self.seed, trial, CASES.index(case)]); k = .3 if self.mild else 1.
        for a, b in self.base.items(): getattr(m, a)[:] = b
        f = 1 + k * r.uniform(-.05, .05, m.nbody); m.body_mass[:] *= f; m.body_inertia[:] *= f[:, None]; tr = m.body("waist_pitch").id; m.body_mass[tr] += k * r.uniform(-1.5, 4); m.body_ipos[tr] += k * r.uniform(-1, 1, 3) * [.03, .02, .04]
        load = [0. if self.mild else c.payload * r.uniform() for _ in range(2)]
        for s, w in zip(("left", "right"), load): m.body_mass[m.body(f"{s}_wrist_side").id] += w
        for g in range(m.ngeom):
            if m.geom(g).name.endswith("ankle_roll_0"): m.geom_friction[g, 0] = .8 + k * (r.uniform(.35, 1.2) - .8)
        d = mujoco.MjData(m); mujoco.mj_setConst(m, d); mujoco.mj_resetData(m, d); d.qpos[:3] = [0, 0, .785]; d.qpos[3:7] = [1, 0, 0, 0]; d.qpos[7:] = R.q0 + k * .05 * r.uniform(-1, 1, R.n); d.qvel[:2] = k * .3 * r.uniform(-1, 1, 2)
        zero, kp, kd, st = k * .02 * r.uniform(-1, 1, R.n), R.kp * (1 + k * .15 * r.uniform(-1, 1)), R.kd * (1 + k * .25 * r.uniform(-1, 1)), 1 + k * (r.uniform(.85, 1.05, R.n) - 1); ad = int(r.integers(0, 5 if not self.mild else 2)); od = int(r.integers(0, 2)) if not self.mild else 0
        phase = -.35 if r.uniform() < .5 else math.pi - .35; a = np.zeros(R.na); at = R.hang.copy(); goal = at.copy(); t_arm = 0; cmd = np.array([0, 0, 0, H0, 0.]); want = np.array([vx, vy, wz, h, lean]); tq2 = np.zeros(R.n); mv = 0.; ftc = [m.sensor(s + "_touch").adr[0] for s in ("left", "right")]
        if prop: d.mocap_pos[prop - 1] = [1.0 + r.uniform(0, .3), r.uniform(-.3, .3), .132 if prop == 1 else r.uniform(.01, .03) - .06]; b = r.uniform(-.3, .3) / 2; d.mocap_quat[prop - 1] = [math.cos(b), 0, 0, math.sin(b)]

        def frame(noise=True):
            w, x, y, z = d.qpos[3:7]; g = -np.array([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]); om, jq, jv = d.qvel[3:6].copy(), d.qpos[7:] - R.q0, d.qvel[6:].copy(); u = lambda n, s: (.5 if self.mild else 1.) * s * r.uniform(-1, 1, n) if noise else 0.
            return np.concatenate([(om + u(3, .15)) * .25, g + u(3, .03), [cmd[0], cmd[1], cmd[2], (cmd[3] - H0) * 4, cmd[4], math.sin(phase) * mv, math.cos(phase) * mv], (jq + zero + u(R.n, .01))[self.seen], (jv + u(R.n, .5))[self.seen] * .05, (at - R.hang).ravel(), a])
        H = [frame(False)] * 4; tgt = R.q0.copy(); push = int(r.uniform(3, 6) / PDT); path = []; up = True; T = int(seconds / PDT); V = []; hl = []; steps = 0; settle = int(3.5 / PDT); arm_err = []
        for t in range(T):
            a = self.pi(np.concatenate(H[od:od + 3])); old = tgt; phase = (phase + 2 * math.pi * PDT / c.period) % (2 * math.pi)
            if arms == "move" and t >= t_arm: goal = self.alo + (self.ahi - self.alo) * r.uniform(0, 1, (2, 7)); t_arm = t + int(r.uniform(1, 4) / PDT)
            if arms == "reach": goal = np.array([[-1.45, .12, 0, -.15, 0, 0, 0], [-1.45, -.12, 0, -.15, 0, 0, 0]]); goal[:, 0] -= 0
            g = goal.copy()
            if arms == "hang": sw = .22 * math.sin(phase) * mv * np.clip(cmd[0] / .7, -1, 1); g[0, 0] += sw; g[1, 0] -= sw
            sp = np.array(ARM_SPEED) * PDT; at = at + np.clip(g - at, -sp, sp); ref = base_pose(R, torch.tensor(cmd[3], dtype=torch.float32), torch.tensor(cmd[4], dtype=torch.float32), torch.tensor(R.q0, dtype=torch.float32)).numpy().astype(float); s0 = math.sin(math.pi * (.5 - c.swing))
            for i, (sd, s) in enumerate((("left", 1), ("right", -1))):
                q = max(0, (s * math.sin(phase) * mv - s0) / (1 - s0)) * c.gait_ff
                for j, kk in (("hip_pitch", -1), ("knee", 2), ("ankle_pitch", -1)): ref[R.ix[f"{sd}_{j}"]] += kk * q
            ref[R.arm.ravel()] = at.ravel(); ref[R.act] += a * R.act_scale; tgt = np.clip(ref, R.lo, R.hi); push -= 1
            if push <= 0 and not self.mild: an = r.uniform(0, 2 * math.pi); p = r.uniform() * .6; d.qvel[:2] += p * np.array([math.cos(an), math.sin(an)]); d.qvel[3:6] += .3 * r.uniform(-1, 1, 3); push = int(r.uniform(3, 7) / PDT)
            ub = d.body(tr).xmat.reshape(3, 3).T @ [0, 0, 1.]; hold = np.zeros(R.n); hold[R.arm.ravel()] = self.weigh(torch.tensor(d.qpos[None, 7:], dtype=torch.float32), torch.tensor(ub[None], dtype=torch.float32))[0].numpy().ravel()
            for s in range(SUB):
                jq, jv = d.qpos[7:], d.qvel[6:]; tau = kp * ((old if s < ad else tgt) - jq - zero) - kd * jv + hold; lim = st * R.peak * np.clip((R.v0 - np.sign(tau) * jv) / (R.v0 - R.v_peak), 0, 1); tau = np.clip(tau, -lim, lim); d.ctrl[:] = tau - R.friction * np.tanh(jv / R.vs); mujoco.mj_step(m, d); tq2 += tau ** 2 / SUB
            x = d.body(tr).xmat.reshape(3, 3); w, qx, qy, qz = d.qpos[3:7]; yaw = math.atan2(2 * (w * qz + qx * qy), 1 - 2 * (qy ** 2 + qz ** 2)); ln = math.asin(np.clip(math.cos(yaw) * x[0, 2] + math.sin(yaw) * x[1, 2], -1, 1))
            if d.qpos[2] < .36 or x[2, 2] < .2 or not np.isfinite(d.qpos[2]): up = False
            if keep: path.append(np.concatenate([d.qpos, d.mocap_pos.ravel(), d.mocap_quat.ravel()]))
            if not up: break
            if t > settle: vx_, vy_ = d.qvel[:2]; V.append([math.cos(yaw) * vx_ + math.sin(yaw) * vy_, -math.sin(yaw) * vx_ + math.cos(yaw) * vy_, d.qvel[5]]); hl.append([d.qpos[2], ln]); arm_err.append(np.abs(d.qpos[7:][R.arm] - at).max())
            cmd = cmd + np.clip(want - cmd, [-9, -9, -9, -.25 * PDT, -.8 * PDT], [9, 9, 9, .25 * PDT, .8 * PDT]); mv = float(np.abs(cmd[:3]).sum() > 0); H = [frame()] + H[:3]
        V = np.mean(V, 0) if V else np.zeros(3); hl = np.mean(hl, 0) if hl else np.zeros(2); w3 = want[:3]; ok = up and (True if prop == 1 else (V @ w3 >= .7 * (w3 @ w3) if w3.any() else np.linalg.norm(V[:2]) < .08)) and abs(hl[0] - h) < .05 and abs(hl[1] - lean) < .15
        return dict(case=name, up=bool(up), ok=bool(ok), time=(t + 1) * PDT, v=V.tolist(), h=float(hl[0]), lean=float(hl[1]), arm=float(np.mean(arm_err)) if arm_err else 9., rms=np.sqrt(tq2 / (t + 1)).tolist(), end=d.qpos[:2].tolist(), path=np.array(path, np.float32) if keep else None)


def work(x):
    global B
    ck, mild, seed, case, trials, sec, keep = x; torch.set_num_threads(1); B = Bot(ck, mild, seed); return [B.run(CASES[case], t, sec, keep and t == 0) for t in trials]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--ckpt", required=True); p.add_argument("--trials", type=int, default=64); p.add_argument("--seconds", type=float, default=12); p.add_argument("--procs", type=int, default=24); p.add_argument("--seed", type=int, default=777); p.add_argument("--mild", action="store_true"); p.add_argument("--out"); p.add_argument("--paths")
    a = p.parse_args(); ck = torch.load(a.ckpt, map_location="cpu", weights_only=True); ck = {k: ck[k] for k in ("net", "cfg", "iter", "steps")}; ck["net"] = {k: v for k, v in ck["net"].items() if k.startswith(("no.", "pi."))}; R = BodyRobot()
    jobs = [(ck, a.mild, a.seed, c, list(range(i, min(i + 8, a.trials))), a.seconds, bool(a.paths)) for c in range(len(CASES)) for i in range(0, a.trials, 8)]
    with mp.get_context("spawn").Pool(a.procs) as P: res = [y for x in P.imap_unordered(work, jobs) for y in x]
    print(f"{'mild' if a.mild else 'hard'} test on ordinary MuJoCo, {a.trials} trials of {a.seconds:.0f} s each, seed {a.seed}, checkpoint at iteration {ck['iter']} ({ck['steps']/1e6:.0f} M steps)\n{'task':28s}{'stayed up':>11s}{'did it':>9s}{'speed x y turn':>22s}{'height':>8s}{'lean':>7s}{'arm off':>9s}  hottest motor, rms / continuous"); S = {}
    for c in CASES:
        r = [x for x in res if x["case"] == c[0]]; live = [x for x in r if x["up"]] or r; f = lambda k: np.mean([x[k] for x in live], 0); q = f("rms") / R.cont; j = int(q.argmax()); v = f("v"); S[c[0]] = dict(trials=len(r), up=sum(x["up"] for x in r), ok=sum(x["ok"] for x in r), speed=v.tolist(), height=float(f("h")), lean=float(f("lean")), hottest=[R.names[j], float(f("rms")[j]), float(R.cont[j])])
        print(f"{c[0]:28s}{S[c[0]]['up']:7d}/{len(r):<3d}{S[c[0]]['ok']:5d}/{len(r):<3d}{v[0]:+8.2f}{v[1]:+7.2f}{v[2]:+7.2f}{f('h'):8.2f}{np.rad2deg(f('lean')):6.0f}°{np.rad2deg(f('arm')):8.1f}°  {R.names[j]} {f('rms')[j]:.0f}/{R.cont[j]:.0f} Nm")
    if a.out: json.dump(S, open(a.out, "w"), indent=1)
    if a.paths: np.savez_compressed(a.paths, **{x["case"]: x["path"] for x in res if x["path"] is not None})
