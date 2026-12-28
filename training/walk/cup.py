"""Task cup: take a cup from the counter, turn it over, set it upside down in the upper rack.

The policy corrects a planned motion (walk/cup_plan.py) from what it senses: joint angles, where the cup and its place are relative to the
hand (noisy, as from a camera), and its last command. Legs and waist are not simulated here; the torso follows the plan and sways the way a
standing robot does. 50 Hz policy, 200 Hz joint loop, 7 arm motors with their own torque limits, 16 driven hand joints.
"""
import json, math
import mujoco, numpy as np, torch
from walk.cfg import Cfg
from walk.jobs import done
from walk.cup_plan import LIB, META, OPEN, PDT, TEND, XML

SUB, NH, NA = 4, 16, 23


class MjSim:
    """ordinary MuJoCo, one world after another; same surface as WarpSim. For scoring."""
    def __init__(self, xml, n, device, params):
        import copy; self.n, self.dev = n, device; m0 = mujoco.MjModel.from_xml_path(xml); self.ms = []; self.m = m0
        for i in range(n):
            m = copy.copy(m0); k = params["body_mass"][i] / np.maximum(m0.body_mass, 1e-9); m.body_inertia[:] = m0.body_inertia * k[:, None]
            for f, v in params.items(): getattr(m, f)[:] = v[i]
            mujoco.mj_setConst(m, mujoco.MjData(m)); self.ms.append(m)
        self.ds = [mujoco.MjData(m) for m in self.ms]; self.nq, self.nv = m0.nq, m0.nv; self.pull()

    def pull(self):
        f = lambda k: torch.as_tensor(np.array([getattr(d, k) for d in self.ds]), dtype=torch.float32, device=self.dev); self.qpos, self.qvel, self.bias = f("qpos"), f("qvel"), f("qfrc_bias"); self.xpos, self.xquat = f("xpos"), f("xquat")

    def set_mocap(self, ids, p, k=0):
        for i, a in zip(ids.tolist(), p.double().cpu().numpy()): self.ds[i].mocap_pos[k] = a

    def set_state(self, ids, q, v):
        for i, a, b in zip(ids.tolist(), q.double().cpu().numpy(), v.double().cpu().numpy()): d = self.ds[i]; k = d.mocap_pos.copy(); mujoco.mj_resetData(self.ms[i], d); d.mocap_pos[:] = k; d.qpos[:] = a; d.qvel[:] = b; mujoco.mj_forward(self.ms[i], d)
        self.pull()

    def step(self, ctrl):
        for m, d, c in zip(self.ms, self.ds, ctrl.double().cpu().numpy()): d.ctrl[:] = c; mujoco.mj_step(m, d)
        self.pull()


class CupRobot:
    def __init__(self): self.info = json.load(open(META)); self.na = NA


class CupEnv:
    def __init__(self, cfg: Cfg, device, engine="warp", rank=0, threads=2, plans=None):
        self.cfg, self.dev, self.R, self.n, self.na = cfg, torch.device(device), CupRobot(), cfg.envs, NA; n = self.n; I = self.R.info; self.t = lambda a, d=torch.float32: torch.as_tensor(np.asarray(a), dtype=d, device=self.dev)
        self.plans = self.t(np.load(LIB)["plans"] if plans is None else plans); self.len = self.plans.shape[1] - 11; m = mujoco.MjModel.from_xml_path(XML); rng = np.random.default_rng(cfg.seed * 1000 + rank); dr = cfg.dr; cup = m.body("cup").id
        P = dict(body_mass=np.repeat(m.body_mass[None], n, 0), geom_friction=np.repeat(m.geom_friction[None], n, 0), dof_armature=np.repeat(m.dof_armature[None], n, 0))
        P["body_mass"][:, cup] = .25 + dr * (rng.uniform(.12, .45, n) - .25); self.mu = .5 + dr * (rng.uniform(.3, .9, n) - .5); fix = np.array([m.geom_bodyid[g] == 0 for g in range(m.ngeom)]); P["geom_friction"][:, ~fix, 0] *= (self.mu / .5)[:, None]; P["geom_friction"][:, fix, 0] = .5 + dr * (rng.uniform(.25, .7, n) - .5)[:, None]
        P["dof_armature"][:, 4:m.nv - 6] *= 1 + dr * rng.uniform(-.15, .15, (n, m.nv - 6 - 4)); self.load = self.t(np.stack([P["body_mass"][:, cup] * 4 - 1, self.mu * 2 - 1], 1))
        if engine == "warp":
            from walk.sim import WarpSim
            s = self.sim = WarpSim(XML, n, self.dev, P, nconmax=110, njmax=700); s.bias = s._t(s.wd.qfrc_bias); s.xpos = s._t(s.wd.xpos); s.xquat = s._t(s.wd.xquat)
        else: self.sim = MjSim(XML, n, self.dev, P)
        self.g = torch.Generator(self.dev); self.g.manual_seed(cfg.seed * 1000 + rank); self.w, self.cu = m.body("wrist_side").id, int(m.jnt_qposadr[m.joint("cup").id]); self.cv = int(m.jnt_dofadr[m.joint("cup").id])
        jh = [m.actuator_trnid[a, 0] for a in range(11, 27)]; self.hq, self.hv = self.t([m.jnt_qposadr[j] for j in jh], torch.long), self.t([m.jnt_dofadr[j] for j in jh], torch.long); self.hlo, self.hhi = self.t([m.jnt_range[j][0] for j in jh]), self.t([m.jnt_range[j][1] for j in jh])
        self.kp, self.kd, self.peak, self.cont = (self.t(I[k]) for k in ("kp", "kd", "peak", "cont")); self.wt = self.t([I['wrist'][k] for k in ('pitch_peak', 'side_peak', 'pitch_cont', 'side_cont')]); self.wd = self.t(np.deg2rad(I['wrist']['deg'])); self.wmax = math.radians(62.); self.alo, self.ahi = self.t([j["lo"] for j in I["arm"]]), self.t([j["hi"] for j in I["arm"]]); self.flip = self.t([-1., 1., -1.]); self.open = self.t(OPEN)
        self.scale = self.t([cfg.cup_arm] * 7 + [cfg.cup_hand] * NH); self.leg = torch.arange(7, device=self.dev); self.obs_dim = 7 + 7 + 16 + 7 + 16 + 7 + 2 + 6 + 6 + 6 + 2 + NA; self.priv_dim = self.obs_dim + 6 + 6 + 3 + 2 + 6 + 16
        z = lambda *s: torch.zeros(n, *s, device=self.dev); L = lambda: torch.zeros(n, dtype=torch.long, device=self.dev)
        self.a, self.a1, self.heat, self.lin_err, self.zero, self.kpm, self.kdm, self.seen, self.seen1, self.place = z(NA), z(NA), z(7), z(), z(7), z(1), z(1), z(3), z(3), z(3); self.pl, self.age, self.hold, self.adelay = L(), L(), L(), L(); self.sway, self.swayp, self.off, self.tq = z(4, 2), z(4, 2), z(4), z(7)
        self.ia = self.iv = torch.arange(4, 11, device=self.dev); self.target = z(27); self.target1 = z(27); self.level = cfg.cmd_start; self.terms = {}; self.fixed = None; self.done_ok = z(); self.reset(torch.arange(n, device=self.dev)); self.hold[:] = (self.u(n) * self.len).long()

    def u(self, *s, lo=0., hi=1.): return lo + (hi - lo) * torch.rand(*s, generator=self.g, device=self.dev)

    def torso(self):
        """height and lean of the upper body"""
        return self.sim.qpos[:, 2:4]

    def basev(self): return self.sim.qvel[:, :4] * 2

    def ref(self, ahead=0):
        i = (self.age - self.hold).clamp(min=0) + ahead; return self.plans[self.pl, i.clamp(max=self.plans.shape[1] - 1)]

    def base(self, ahead=0):
        """where the torso really is: the plan plus standing off the mark plus sway"""
        s = (self.sway * torch.sin(self.swayp + (self.age[:, None, None] + ahead) * PDT * 2 * math.pi * self.t([.35, 1.1]))).sum(2); return self.ref()[:, :4] + self.off + s

    def reset(self, ids):
        k = len(ids)
        if k == 0: return
        d = self.cfg.dr * self.level; U = lambda *s: self.u(k, *s, lo=-1); self.pl[ids] = (self.u(k) * len(self.plans)).long() if self.fixed is None else self.fixed[ids]; self.age[ids] = 0; self.hold[ids] = (self.u(k) * 20).long()
        self.off[ids] = d * U(4) * self.t([.025, .025, .012, .03]); self.sway[ids] = d * self.u(k, 4, 2) * self.t([[.015, .006], [.012, .006], [.022, .006], [.05, .015]]); self.swayp[ids] = self.u(k, 4, 2, hi=2 * math.pi)
        r = self.ref()[ids]; q = torch.zeros(k, self.sim.nq, device=self.dev); q[:, :4] = self.base()[ids]; q[:, 4:11] = r[:, 4:11] + d * .06 * U(7); q[:, self.hq] = (r[:, 11:27] + d * .08 * U(16)).clamp(self.hlo + .01, self.hhi - .01); c = self.cu; yaw = U(1) * math.pi
        q[:, c:c + 2] = r[:, 27:29] + d * self.cfg.cup_off * U(2); q[:, c + 2] = r[:, 29] + .0005; q[:, c + 3] = torch.cos(yaw[:, 0] / 2); q[:, c + 6] = torch.sin(yaw[:, 0] / 2); self.sim.set_state(ids, q, torch.zeros(k, self.sim.nv, device=self.dev))
        for x in (self.a, self.a1): x[ids] = 0.
        self.heat[ids] = .2; self.zero[ids] = d * .015 * U(7); self.kpm[ids] = 1 + d * .2 * U(1); self.kdm[ids] = 1 + d * .3 * U(1); self.seen[ids] = d * .006 * U(3); self.seen1[ids] = d * .006 * U(3); self.adelay[ids] = (self.u(k) * 5).long(); t = torch.cat([q[:, :4], r[:, 4:27]], 1); self.target[ids] = t; self.target1[ids] = t; self.done_ok[ids] = 0.

    def limits(self):
        """peak and continuous torque of the arm now: the two rod motors of the wrist are weaker when the hand is pitched"""
        p = self.sim.qpos[:, self.ia[5]].contiguous().clamp(self.wd[0] + 1e-4, self.wd[-1] - 1e-4); i = torch.bucketize(p, self.wd).clamp(1, len(self.wd) - 1); u = (p - self.wd[i - 1]) / (self.wd[i] - self.wd[i - 1]); w = self.wt[:, i - 1] * (1 - u) + self.wt[:, i] * u
        pk, ct = self.peak.repeat(self.n, 1), self.cont.repeat(self.n, 1); pk[:, 5:7] = w[:2].T; ct[:, 5:7] = w[2:].T; return pk, ct

    def wrist(self, q):
        """how far beyond what the two rods can reach: |pitch| + 1.2 |side| over 62 degrees"""
        return (q[:, 5].abs() + 1.2 * q[:, 6].abs() - self.wmax).clamp(min=0)

    def hand(self):
        w, x, y, z = self.sim.xquat[:, self.w].unbind(1); R = torch.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3); return self.sim.xpos[:, self.w], R * self.flip

    def cup(self):
        q = self.sim.qpos[:, self.cu:self.cu + 7]; w, x, y, z = q[:, 3:].unbind(1); return q[:, :3], torch.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1)

    def parts(self, noise):
        d = self.cfg.noise * self.level if noise else 0.; N = lambda x, s: x + d * s * self.u(*x.shape, lo=-1) if d else x; q, v = self.sim.qpos, self.sim.qvel; p, R = self.hand(); c, ax = self.cup(); loc = lambda u: (R.transpose(1, 2) @ u[..., None])[..., 0]; r, r1 = self.ref(), self.ref(8)
        i = (self.age - self.hold).clamp(min=0).float() / self.len * 2 * math.pi
        return torch.cat([N(q[:, self.ia] + self.zero * bool(d), .005), N(v[:, self.iv], .2) * .2, N(q[:, self.hq], .02), (r[:, 4:11] - q[:, self.ia]) * 4, r[:, 11:27], (r1[:, 4:11] - r[:, 4:11]) * 4, N((self.torso() - r[:, 2:4]) * 10, .05),
                          N(loc(c - p) + self.seen * bool(d), .003) * 8, N(loc(ax), .03), N(loc(r[:, 27:30] - p) + self.seen1 * bool(d), .003) * 8, loc(r[:, 30:33]), N(loc(r1[:, 27:30] - p) + self.seen1 * bool(d), .003) * 8, loc(r1[:, 30:33]), torch.stack([torch.sin(i), torch.cos(i)], 1), self.a], 1)

    def observe(self):
        c = self.cv; v = self.sim.qvel; o = self.parts(True); return o, torch.cat([self.parts(False), v[:, c:c + 6] * .5, self.basev(), self.kpm - 1, self.kdm - 1, self.off[:, :3] * 30, self.load, self.seen * 100, self.seen1 * 100, self.sim.qvel[:, self.hv] * .1], 1)

    def step(self, a):
        s = self.sim; a = a.clamp(-5, 5); self.a1, self.a = self.a, a.clone(); self.target1 = self.target.clone(); r = self.ref(1); t = r[:, :27].clone(); t[:, 4:11] = (t[:, 4:11] + a[:, :7] * self.scale[:7]).clamp(self.alo, self.ahi); t[:, 11:] = (t[:, 11:] + a[:, 7:] * self.scale[7:]).clamp(self.hlo, self.hhi); b0 = self.base(); self.age += 1; b1 = self.base(); t[:, :4] = b1; x = (t[:, 9].abs() + 1.2 * t[:, 10].abs()).clamp(min=1e-6); t[:, 9:11] = t[:, 9:11] * (self.wmax / x).clamp(max=1)[:, None]; self.target = t; tq = 0.; pk, self.ct = self.limits()
        for k in range(SUB):
            g = torch.where((k < self.adelay)[:, None], self.target1, self.target); u = g.clone(); u[:, :4] = b0 + (b1 - b0) * (k / SUB); tau = self.kp * self.kpm * (g[:, 4:11] - s.qpos[:, 4:11] - self.zero) - self.kd * self.kdm * s.qvel[:, 4:11] + s.bias[:, 4:11]; tau = torch.maximum(torch.minimum(tau, pk), -pk); u[:, 4:11] = tau; s.step(u); tq = tq + tau ** 2 / SUB
        self.heat = self.heat + PDT / self.cfg.heat_tau * (tq / self.ct ** 2 - self.heat); return self.reward(tq)

    def reward(self, tq, job="cup", low=.5):
        c = self.cfg; r = self.ref(); p, R = self.hand(); q, ax = self.cup(); v = self.sim.qvel[:, self.cv:self.cv + 3]; e = (q - r[:, 27:30]).norm(dim=1); tilt = 1 - (ax * r[:, 30:33]).sum(1); r1 = self.ref(1); vr = (r1[:, 27:30] - r[:, 27:30]) / PDT; i = self.age - self.hold; late = i >= self.len; sq = lambda x: (x ** 2).sum(1); self.lin_err = e
        after = r[:, 32] < -.999; spread = (self.sim.qpos[:, self.hq] - r[:, 11:27]).abs().mean(1); away = (self.sim.qpos[:, self.ia] - r[:, 4:11]).norm(dim=1); vrel = (v - vr).norm(dim=1)
        T = dict(cup=2 * torch.exp(-e / .03), axis=torch.exp(-tilt / .05), smooth=-.5 * vrel.clamp(max=2), arm=.4 * torch.exp(-away / .25), fingers=.3 * torch.exp(-spread / .2), rate=-c.cup_rate * sq(self.a - self.a1), size=-.004 * sq(self.a), torque=-.1 * (tq / self.peak ** 2).sum(1), heat=-.3 * (self.heat - 1).clamp(0, 4).sum(1), wrist=-3 * self.wrist(self.sim.qpos[:, self.ia]))
        if job == "plate": T["near"] = 1.5 * torch.exp(-e / .1); late_ = (i > .64 * self.len).float(); T["fine"] = (1 + late_) * torch.exp(-e / .01); T["turn"] = (1 + late_) * torch.exp(-tilt / .012)       # a slot is 4 cm wide: near the rack a centimetre and a few degrees matter
        lost = (e > .16) | (q[:, 2] < low) | ~torch.isfinite(e) | (tilt > 1.2); good = late & done(job, q, ax, v.norm(dim=1), r[:, 27:33], c.cup_tol); self.done_ok = good.float(); T["done"] = c.done_w * good.float() / PDT; self.terms = T
        x = sum(T.values()) * PDT; return torch.where(lost, torch.full_like(x, -2.), torch.nan_to_num(x)), lost, late & ~lost
