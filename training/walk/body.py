"""One controller for the whole body: walk at a commanded speed, stand at a commanded height and lean, while the arms follow goals of their own.

The network moves legs and waist. The arms are driven to joint goals by their own springs plus the torque that holds their weight, so any
planner (inverse kinematics, a person, later a manipulation policy) can use them; the network learns to keep the balance whatever they do.
Command, 5 numbers: speed x, y (m/s), turn (rad/s), pelvis height (m), forward lean of the upper body (rad).
"""
import math
import mujoco, numpy as np, torch
from .cfg import Cfg
from .env import DT, Env, HIST, PDT, SUB
from .robot import Robot, ROOT
from .sim import WarpSim, sample_models
import os

XML2 = os.path.join(ROOT, "reach.xml")
H0 = .775                              # m, pelvis height when upright
LEGS = ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")
ARM = ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw", "wrist_pitch", "wrist_side")
# range of arm goals for the left arm, rad (the right arm is the mirror image)
ARM_LO = (-1.9, .10, -.9, -1.9, -1.0, -.6, -.3)
ARM_HI = (.35, 1.15, .9, -.10, 1.0, .6, .3)
ARM_SPEED = (2.5, 2.0, 2.5, 3.0, 3.0, 3.0, 3.0)       # rad/s, fastest goal movement
ARM_KP = (200, 200, 80, 150, 20, 20, 20); ARM_KD = (12, 12, 3, 7, .8, .8, .8)
WAIST = ("waist_yaw", "waist_roll", "waist_pitch")


class BodyRobot(Robot):
    """same motors and gains as Robot, other action list and stiffer arms"""
    def __init__(self):
        super().__init__(); ix = self.ix; act = [f"{s}_{j}" for s in ("left", "right") for j in LEGS] + list(WAIST)
        for s in ("left", "right"):
            for j, p, d in zip(ARM, ARM_KP, ARM_KD): self.kp[ix[f"{s}_{j}"]] = p; self.kd[ix[f"{s}_{j}"]] = d
        self.act_names = act; self.act = np.array([ix[a] for a in act]); self.na = len(act)
        sc = {"hip_pitch": .5, "knee": .5, "ankle_pitch": .4, "hip_roll": .3, "hip_yaw": .3, "ankle_roll": .3, "waist": .2}
        self.act_scale = np.array([next(v for k, v in sc.items() if k in a) for a in act]); sw = lambda n: n.replace("left_", "@").replace("right_", "left_").replace("@", "right_")
        self.act_mir = np.array([act.index(sw(a)) for a in act]); self.act_mir_sign = self.mir_sign[self.act]
        self.arm = np.array([[ix[f"{s}_{j}"] for j in ARM] for s in ("left", "right")])
        self.arm_sign = np.array([1., -1., -1., 1., -1., 1., -1.])                                  # left goal -> right goal
        self.hang = self.q0[self.arm]


def base_pose(R, h, lean, out):
    """legs and waist for a pelvis height and a lean, feet flat: a plain two-link leg, no balance in it (the network adds that). out: (..., n), changed in place"""
    ix = R.ix; c = ((h - .09) / .37).clamp(.6, 1.985); s = torch.acos(c / 2).clamp(max=.62); t = torch.acos((c - torch.cos(s)).clamp(-1, 1)); w = lean * .5; p = lean - w
    for sd in ("left", "right"): out[..., ix[sd + "_hip_pitch"]] = -t - p; out[..., ix[sd + "_knee"]] = t + s; out[..., ix[sd + "_ankle_pitch"]] = -s
    out[..., ix["waist_pitch"]] = w; return out


class ArmWeight:
    """torque that holds the arms still against gravity, from the drawn masses (it does not know what the hands carry)"""
    def __init__(self, m, R, dev):
        f = lambda x: torch.as_tensor(np.array(x), dtype=torch.float32, device=dev); B = [[m.body(f"{s}_{j}").id for j in ARM] for s in ("left", "right")]
        self.p, self.c, self.m = f([[m.body_pos[b] for b in a] for a in B]), f([[m.body_ipos[b] for b in a] for a in B]), f([[m.body_mass[b] for b in a] for a in B]) * 9.81
        self.ax = [int(np.argmax(m.jnt_axis[m.body_jntadr[b]])) for b in B[0]]; self.ix = torch.as_tensor(R.arm, device=dev)

    def __call__(self, q, up):
        """q: all joint angles (n, 30); up: the world's up direction seen from the upper body (n, 3); returns (n, 2, 7)"""
        a = q[:, self.ix]; n = len(q); R = torch.eye(3, device=q.device).expand(n, 2, 3, 3); t = torch.zeros(n, 2, 3, device=q.device); P, A, Cm = [], [], []
        for k in range(7):
            t = t + (R @ self.p[:, k, :, None])[..., 0]; s, c = torch.sin(a[..., k]), torch.cos(a[..., k]); i, j = [(1, 2), (2, 0), (0, 1)][self.ax[k]]
            A.append(R[..., self.ax[k]]); ci, cj = R[..., i], R[..., j]; N = [None] * 3; N[self.ax[k]] = R[..., self.ax[k]]; N[i] = c[..., None] * ci + s[..., None] * cj; N[j] = -s[..., None] * ci + c[..., None] * cj; R = torch.stack(N, -1)
            P.append(t); Cm.append(t + (R @ self.c[:, k, :, None])[..., 0])
        g = up[:, None].expand(n, 2, 3); out = []; F = torch.zeros(n, 2, device=q.device); M = torch.zeros(n, 2, 3, device=q.device)
        for k in reversed(range(7)): F = F + self.m[:, k]; M = M + self.m[:, k, None] * Cm[k]; out.append((A[k] * torch.linalg.cross(M - F[..., None] * P[k], g)).sum(-1))
        return torch.stack(out[::-1], -1)


class BodyEnv(Env):
    def __init__(self, cfg: Cfg, device, engine="warp", rank=0, threads=2):
        assert engine == "warp", "task body trains with mujoco-warp only; evaluate it on ordinary MuJoCo with eval_body.py"
        self.cfg, self.dev = cfg, torch.device(device); R = self.R = BodyRobot(); n = self.n = cfg.envs; m = mujoco.MjModel.from_xml_path(XML2); self.weight = float(m.body_subtreemass[1] * 9.81)
        rng = np.random.default_rng(cfg.seed * 1000 + rank); P = sample_models(m, n, rng, cfg.dr)
        for s in ("left", "right"): P["body_mass"][:, m.body(f"{s}_wrist_side").id] += cfg.payload * rng.uniform(0, 1, n) * (rng.uniform(0, 1, n) > .4)
        self.sim = WarpSim(XML2, n, self.dev, P, nconmax=40, njmax=170); self.mocap = self.sim._t(self.sim.wd.mocap_pos); self.mquat = self.sim._t(self.sim.wd.mocap_quat)
        self.g = torch.Generator(self.dev); self.g.manual_seed(cfg.seed * 1000 + rank); t = lambda a, d=torch.float32: torch.as_tensor(np.asarray(a), dtype=d, device=self.dev); self.t = t
        for k in ("peak", "cont", "v0", "v_peak", "friction", "lo", "hi", "kp", "kd", "vs", "q0"): setattr(self, k, t(getattr(R, k)))
        self.act, self.act_scale = t(R.act, torch.long), t(R.act_scale); self.arm = t(R.arm, torch.long); self.na = R.na
        self.sens = {m.sensor(i).name: slice(m.sensor_adr[i], m.sensor_adr[i] + m.sensor_dim[i]) for i in range(m.nsensor)}
        keep = [i for i, a in enumerate(R.names) if "neck" not in a]; self.seen = t(keep, torch.long); self.ns = len(keep); self.leg = t(R.act, torch.long)
        self.quiet = t([i for i, a in enumerate(R.names) if any(k in a for k in ("hip_roll", "hip_yaw", "ankle_roll", "waist_yaw", "waist_roll"))], torch.long)
        self.weigh = ArmWeight(m, R, self.dev); sg = t(R.arm_sign); lo, hi = t(ARM_LO), t(ARM_HI); self.alo = torch.stack([lo, torch.where(sg > 0, lo, -hi)]); self.ahi = torch.stack([hi, torch.where(sg > 0, hi, -lo)])
        self.hang = t(R.hang); self.aspeed = t(ARM_SPEED) * PDT
        self.frame_dim = 13 + 2 * self.ns + 14 + R.na; self.obs_dim = HIST * self.frame_dim; self._mirror_body(keep)
        self.priv_dim = self.frame_dim + 3 + 1 + 2 + 2 + 6 + 1 + 1 + 3 + 2 + len(self.leg) + 4
        self.mass_off = t((P["body_mass"].sum(1) - m.body_mass.sum()) / 5)[:, None]; hands = [m.body(f"{s}_wrist_side").id for s in ("left", "right")]; self.load = t(P["body_mass"][:, hands] - m.body_mass[hands])
        foot = [g for g in range(m.ngeom) if m.geom(g).name.endswith("ankle_roll_0")]; self.fric = t(P["geom_friction"][:, foot, 0].mean(1))[:, None]
        z = lambda *s: torch.zeros(n, *s, device=self.dev); I = lambda: torch.zeros(n, dtype=torch.long, device=self.dev)
        self.a, self.a1, self.a2, self.cmd, self.phase, self.heat = z(R.na), z(R.na), z(R.na), z(5), z(1), z(R.n); self.want = z(5); self.goal, self.atgt, self.swing_on = z(2, 7), z(2, 7), z(1)
        self.target, self.target1, self.zero, self.kpm, self.kdm, self.strength = z(R.n), z(R.n), z(R.n), z(1), z(1), z(R.n); self.hist = z(HIST + cfg.max_obs_delay, self.frame_dim)
        self.adelay, self.odelay, self.age, self.t_cmd, self.t_push, self.t_arm = (I() for _ in range(6)); self.moving = z(1); self.tau, self.fz, self.lin_err, self.lin_v = z(R.n), z(2), z(1), z(3); self.level = cfg.cmd_start; self.auto = True; self.terms = {}
        self.bar_on = z(1); self.reset(torch.arange(n, device=self.dev)); self.age[:] = (self.u(n) * cfg.episode_s / PDT * .9).long()

    def _mirror_body(self, keep):
        R = self.R; pos = {j: i for i, j in enumerate(keep)}; k = [pos[R.mir[j]] for j in keep]; s = [R.mir_sign[j] for j in keep]; ns = self.ns; f = 13; sg = list(R.arm_sign)
        idx = list(range(13)) + [f + i for i in k] + [f + ns + i for i in k] + [f + 2 * ns + 7 + i for i in range(7)] + [f + 2 * ns + i for i in range(7)] + [f + 2 * ns + 14 + i for i in R.act_mir]
        sgn = [-1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, -1] + s + s + sg + sg + list(R.act_mir_sign); self.fr_idx, self.fr_sg = self.t(idx, torch.long), self.t(sgn); F = self.frame_dim
        self.obs_idx = torch.cat([self.fr_idx + h * F for h in range(HIST)]); self.obs_sg = self.fr_sg.repeat(HIST); self.am_idx, self.am_sg = self.t(R.act_mir, torch.long), self.t(R.act_mir_sign)
        leg = [int(i) for i in self.leg]; lp = {j: i for i, j in enumerate(leg)}
        # critic extras: velocity 3, height 1, load 2, sole height 2, sole velocity 6, friction 1, mass 1, foot spacing 3, hand loads 2, motor heat, bar 4
        e = [0, 1, 2, 3, 5, 4, 7, 6, 11, 12, 13, 8, 9, 10, 14, 15, 16, 17, 18, 20, 19] + [21 + lp[R.mir[j]] for j in leg]; b = 21 + len(leg); e += [b, b + 1, b + 2, b + 3]
        es = [1, -1, 1, 1, 1, 1, 1, 1, 1, -1, 1, 1, -1, 1, 1, 1, -1, 1, -1, 1, 1] + [1] * len(leg) + [1, 1, -1, 1]
        self.pr_idx = torch.cat([self.fr_idx, self.t(e, torch.long) + F]); self.pr_sg = torch.cat([self.fr_sg, self.t(es)])

    def new_command(self, ids):
        c, k, L = self.cfg, len(ids), self.level; still = self.u(k, 1) < c.p_still; walk = ~still
        v = torch.stack([self.u(k, lo=c.vx[0] * L, hi=c.vx[1] * L), self.u(k, lo=-c.vy * L, hi=c.vy * L), self.u(k, lo=-c.wz * L, hi=c.wz * L)], 1) * walk
        v = torch.where((v[:, :2].norm(dim=1, keepdim=True) < .08) & (v[:, 2:].abs() < .1), torch.zeros_like(v), v); still = v.abs().sum(1, keepdim=True) == 0
        d = self.u(k, 1) * (self.u(k, 1) > .3); d = d * torch.where(still, 1., .35); lean = (d * c.lean * self.u(k, 1, lo=.5, hi=1.1) + (self.u(k, 1) > .6) * self.u(k, 1) * torch.where(still, .7, .2) * c.lean).clamp(max=c.lean) * L
        self.want[ids] = torch.cat([v, H0 - d * (H0 - c.h_low) * L, lean], 1); self.t_cmd[ids] = (self.u(k, lo=3, hi=8) / PDT).long()
        # things in the way, straight ahead of the commanded direction
        q = self.sim.qpos[ids]; y = self.yaw(q[:, 3:7]) + torch.atan2(v[:, 1], v[:, 0]); go = v[:, :2].norm(dim=1) > .15; far = torch.full((k,), -3., device=self.dev)
        for i, (p, lo, hi) in enumerate(((c.p_bar, .75, 1.6), (c.p_plate, .55, 1.6))):
            on = go & (self.u(k) < p * (L > .7)); r = self.u(k, lo=lo, hi=hi); off = self.u(k, lo=-.35, hi=.35); z = self.u(k, lo=.10, hi=.36) if i == 0 else self.u(k, lo=.0, hi=.03) - .06
            self.mocap[ids, i] = torch.stack([q[:, 0] + r * torch.cos(y) - off * torch.sin(y), q[:, 1] + r * torch.sin(y) + off * torch.cos(y), torch.where(on, z, far)], 1); h = y / 2 + self.u(k, lo=-.3, hi=.3) / 2; self.mquat[ids, i] = torch.stack([torch.cos(h), 0 * h, 0 * h, torch.sin(h)], 1)

    def new_arms(self, ids):
        c, k = self.cfg, len(ids); L = min(1., self.level * 1.2); go = (self.u(k, 1, 1) < c.p_arms * L); each = self.u(k, 2, 1) < .8
        g = self.alo + (self.ahi - self.alo) * self.u(k, 2, 7); g = self.hang + (g - self.hang) * L; self.goal[ids] = torch.where(go & each, g, self.hang); self.swing_on[ids] = (~go[:, 0]).float(); self.t_arm[ids] = (self.u(k, lo=1., hi=4.) / PDT).long()

    def reset(self, ids):
        k = len(ids)
        if k == 0: return
        c, R, d = self.cfg, self.R, self.cfg.dr; q = torch.zeros(k, self.sim.nq, device=self.dev); v = torch.zeros(k, self.sim.nv, device=self.dev); yaw = self.u(k, lo=-math.pi, hi=math.pi)
        q[:, 2] = .785; q[:, 3] = torch.cos(yaw / 2); q[:, 6] = torch.sin(yaw / 2); q[:, 7:] = self.q0 + d * .05 * self.u(k, R.n, lo=-1); v[:, :2] = d * .3 * self.u(k, 2, lo=-1); v[:, 3:6] = d * .2 * self.u(k, 3, lo=-1); self.sim.set_state(ids, q, v)
        for x in (self.a, self.a1, self.a2): x[ids] = 0.
        self.atgt[ids] = self.hang; self.cmd[ids] = self.t([0, 0, 0, H0, 0.])
        if self.auto: self.new_command(ids); self.new_arms(ids)
        self.heat[ids] = .3; self.phase[ids] = (self.u(k, 1) > .5).float() * math.pi - .35; self.age[ids] = 0; self.zero[ids] = d * .02 * self.u(k, R.n, lo=-1); self.kpm[ids] = 1 + d * .15 * self.u(k, 1, lo=-1); self.kdm[ids] = 1 + d * .25 * self.u(k, 1, lo=-1)
        self.strength[ids] = 1 + d * (self.u(k, R.n, lo=.85, hi=1.05) - 1); self.adelay[ids] = (self.u(k) * (c.max_act_delay + 1)).long(); self.odelay[ids] = (self.u(k) * (c.max_obs_delay + 1)).long()
        self.t_push[ids] = (self.u(k, lo=c.push_every[0], hi=c.push_every[1]) / PDT).long(); self.target[ids] = self.q0.expand(k, -1); self.target1[ids] = self.target[ids]; self.moving[ids] = 0.; self.hist[ids] = self.frame(noise=False)[ids][:, None]

    def frame(self, noise=True):
        q, v = self.sim.qpos, self.sim.qvel; g = self.rot_inv(q[:, 3:7], self.t([[0., 0., -1.]]).expand(self.n, 3)); w = v[:, 3:6]; jq, jv = q[:, 7:] - self.q0, v[:, 6:]
        if noise and self.cfg.noise > 0: k = self.cfg.noise; N = lambda x, s: x + k * s * self.u(*x.shape, lo=-1); g, w, jq, jv = N(g, .03), N(w, .15), N(jq + self.zero, .01), N(jv, .5)
        c = self.cmd; cm = torch.stack([c[:, 0], c[:, 1], c[:, 2], (c[:, 3] - H0) * 4, c[:, 4]], 1)
        return torch.cat([w * .25, g, cm, self.clock(), jq[:, self.seen], jv[:, self.seen] * .05, (self.atgt - self.hang).flatten(1), self.a], 1)

    def bar_view(self):
        q = self.sim.qpos; d = self.mocap[:, 0] - q[:, :3]; h = self.to_heading(d); on = (self.mocap[:, 0, 2:] > 0).float(); return torch.cat([on, h[:, :2].clamp(-2, 2) * on, self.mocap[:, 0, 2:] * on], 1)

    def observe(self):
        i = self.odelay[:, None] + torch.arange(HIST, device=self.dev); o = self.hist[torch.arange(self.n, device=self.dev)[:, None], i].flatten(1); q = self.sim.qpos; sp = self.foot_spacing()
        p = torch.cat([self.frame(noise=False), self.lin_v, q[:, 2:3] * 5 - 3.9, self.fz / self.weight, self.S("left_pos")[:, 2:] * 10, self.S("right_pos")[:, 2:] * 10, self.to_heading(self.S("left_vel")), self.to_heading(self.S("right_vel")), self.fric, self.mass_off, sp * 3, self.load, self.heat[:, self.leg], self.bar_view()], 1)
        return o, p

    def refs(self):
        """joint targets before the network's part: leg and waist pose for height and lean, leg lift, arm goals"""
        t = self.q0.expand(self.n, -1).clone(); base_pose(self.R, self.cmd[:, 3], self.cmd[:, 4], t); s = self.clock()[:, 0:1]; s0 = math.sin(math.pi * (.5 - self.cfg.swing)); lift = torch.cat([(s - s0) / (1 - s0), (-s - s0) / (1 - s0)], -1).clamp(min=0); ff = self.cfg.gait_ff * lift
        for i, sd in enumerate(("left", "right")):
            for j, k in (("hip_pitch", -1.), ("knee", 2.), ("ankle_pitch", -1.)): t[:, self.R.ix[f"{sd}_{j}"]] += k * ff[:, i]
        t[:, self.arm.flatten()] = self.atgt.flatten(1); return t, lift

    def step(self, a):
        c, sim = self.cfg, self.sim; a = a.clamp(-6, 6); self.a2, self.a1, self.a = self.a1, self.a, a.clone(); self.target1 = self.target.clone(); self.phase = torch.remainder(self.phase + 2 * math.pi * PDT / c.period, 2 * math.pi)
        # arm goals move at a limited speed; hanging arms swing with the opposite leg
        g = self.goal.clone(); sw = .22 * torch.sin(self.phase[:, 0]) * self.moving[:, 0] * self.swing_on[:, 0] * (self.cmd[:, 0] / .7).clamp(-1, 1); g[:, 0, 0] += sw; g[:, 1, 0] -= sw; self.atgt = self.atgt + torch.maximum(torch.minimum(g - self.atgt, self.aspeed), -self.aspeed)
        t, lift = self.refs(); self.target = t.index_add(1, self.act, a * self.act_scale).clamp(self.lo, self.hi); self.t_push -= 1; hit = self.t_push <= 0
        if c.push > 0:
            ang = self.u(self.n, lo=0, hi=2 * math.pi); p = self.u(self.n) * c.push * hit; kick = torch.zeros_like(sim.qvel); kick[:, 0], kick[:, 1] = p * torch.cos(ang), p * torch.sin(ang); kick[:, 3:6] = .5 * c.push * self.u(self.n, 3, lo=-1) * hit[:, None]
            sim.qvel.add_(kick); self.t_push = torch.where(hit, (self.u(self.n, lo=c.push_every[0], hi=c.push_every[1]) / PDT).long(), self.t_push)
        tq = 0.; fz = 0.; up = self.rot_inv(self.S("torso_quat"), self.t([[0., 0., 1.]]).expand(self.n, 3)); hold = torch.zeros_like(self.target); hold[:, self.arm.flatten()] = self.weigh(sim.qpos[:, 7:], up).flatten(1)
        for s in range(SUB):
            jq, jv = sim.qpos[:, 7:], sim.qvel[:, 6:]; tg = torch.where((s < self.adelay)[:, None], self.target1, self.target); tau = self.kp * self.kpm * (tg - jq - self.zero) - self.kd * self.kdm * jv + hold
            lim = self.strength * self.peak * ((self.v0 - torch.sign(tau) * jv) / (self.v0 - self.v_peak)).clamp(0, 1); tau = torch.maximum(torch.minimum(tau, lim), -lim); sim.step(tau - self.friction * torch.tanh(jv / self.vs)); self.tau = tau; tq = tq + tau ** 2 / SUB; fz = fz + torch.cat([self.S("left_touch"), self.S("right_touch")], 1) / SUB
        self.fz = fz; self.heat = self.heat + PDT / c.heat_tau * (tq / self.cont ** 2 - self.heat); self.tq = tq; self.age += 1; r, fell = self.reward(lift, tq); late = self.age >= int(c.episode_s / PDT); self.t_cmd -= 1; self.t_arm -= 1
        if self.auto:
            ids = (self.t_cmd <= 0).nonzero()[:, 0]; self.new_command(ids) if len(ids) else None; ids = (self.t_arm <= 0).nonzero()[:, 0]; self.new_arms(ids) if len(ids) else None
        self.ramp(); self.hist = torch.cat([self.frame()[:, None], self.hist[:, :-1]], 1); return r, fell, late & ~fell

    def ramp(self):
        """speed commands jump, height and lean move at 0.25 m/s and 0.8 rad/s"""
        k = self.t([9., 9., 9., .25 * PDT, .8 * PDT]); self.cmd = self.cmd + torch.maximum(torch.minimum(self.want - self.cmd, k), -k); self.moving = (self.cmd[:, :3].abs().sum(1, keepdim=True) > 0).float()

    def reward(self, lift, tq):
        c, q, v = self.cfg, self.sim.qpos, self.sim.qvel; vb = self.to_heading(v[:, :3]); self.lin_v = vb; w = v[:, 3:6]; y = self.yaw(q[:, 3:7]); cy, sy = torch.cos(y), torch.sin(y); H = lambda u: torch.stack([cy * u[:, 0] + sy * u[:, 1], -sy * u[:, 0] + cy * u[:, 1]], 1)
        up, ut = H(self.up_xy(q[:, 3:7])), H(self.up_xy(self.S("torso_quat"))); lean = torch.asin(ut[:, 0].clamp(-1, 1)); el = ((self.cmd[:, :2] - vb[:, :2]) ** 2).sum(1); ey = (self.cmd[:, 2] - w[:, 2]) ** 2; self.lin_err = el.sqrt(); mv = self.moving[:, 0]; sq = lambda x: (x ** 2).sum(1)
        bar = self.bar_view(); block = (bar[:, 0] > 0) & (bar[:, 1:3].norm(dim=1) < .95) & ((bar[:, 1:3] * self.cmd[:, :2]).sum(1) > 0)      # a bar it cannot pass: speed is not asked for there
        air = lift > 0; con = self.fz > 25.; z = torch.cat([self.S("left_pos")[:, 2:], self.S("right_pos")[:, 2:]], 1); vf = torch.stack([self.S("left_vel"), self.S("right_vel")], 1); fq = [self.up_xy(self.S(s + "_quat")) for s in ("left", "right")]
        jq = q[:, 7:]; ref = self.target_ref; dq = jq - ref; lat = self.foot_spacing()[:, 1]; mid = (self.lo + self.hi) / 2; half = (self.hi - self.lo) / 2; free = ~block
        T = dict(lin=c.w_lin * torch.where(block, torch.full_like(el, .6), torch.exp(-el / .15)), yaw=c.w_yaw * torch.where(block, torch.full_like(el, .6), torch.exp(-ey / .2)), alive=torch.full_like(el, c.w_alive),
                 h=c.w_h * torch.exp(-(q[:, 2] - self.cmd[:, 3]) ** 2 / .002), lean=c.w_lean * torch.exp(-(lean - self.cmd[:, 4]) ** 2 / .03),
                 contact=c.w_contact * ((con != air).float().mean(1) * 2 - 1) * free, swing=c.w_swing * (torch.exp(-(z - c.lift * lift) ** 2 / .0015) * air).sum(1), slip=-c.w_slip * (vf[..., :2].norm(dim=2) * con).sum(1), flat=-c.w_flat * (sq(fq[0]) + sq(fq[1])),
                 up=-c.w_up * (ut[:, 1] ** 2 + up[:, 1] ** 2), vz=-c.w_vz * v[:, 2] ** 2 * mv, wxy=-c.w_wxy * sq(w[:, :2]), still=-c.w_still * (1 - mv) * (sq(v[:, :2]) * 4 + sq(v[:, 3:6]) * .4 + 2 * (~con).float().sum(1)),
                 torque=-c.w_torque * (tq / self.peak ** 2)[:, self.leg].sum(1), heat=-c.w_heat * (self.heat - 1).clamp(0, 4)[:, self.leg].sum(1), rate=-c.w_rate * (sq(self.a - self.a1) + .3 * sq(self.a - 2 * self.a1 + self.a2)), limit=-c.w_limit * ((jq - mid).abs() - .95 * half).clamp(min=0)[:, self.leg].sum(1),
                 pose=-c.w_pose * sq(dq[:, self.quiet]), sag=-.15 * sq(dq[:, self.leg]), feet=-c.w_feet * ((.15 - lat).clamp(min=0) + (lat - .32).clamp(min=0)), impact=-c.w_impact * (self.fz / self.weight - 1.6).clamp(0, 3).sum(1))
        self.terms = T; r = (sum(T.values()) * PDT).clamp(min=-.04); fell = (q[:, 2] < .36) | (up.abs().max(1)[0] > .94) | (ut[:, 1].abs() > .7) | (lean > 1.35) | (lean < -.7) | ~torch.isfinite(r); return torch.where(fell, torch.full_like(r, -c.fall), r), fell

    @property
    def target_ref(self):
        return base_pose(self.R, self.cmd[:, 3], self.cmd[:, 4], self.q0.expand(self.n, -1).clone())
