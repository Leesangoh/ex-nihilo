"""Velocity-command walking task. Everything here is batched torch code and the same for both physics engines."""
import math
import mujoco, numpy as np, torch
from .cfg import Cfg
from .robot import Robot, XML
from .sim import make_sim, sample_models

HIST = 3; SUB = 4; DT = 0.005; PDT = SUB * DT


def gait_reference(R, cfg, sincos):
    """joint offsets of our own leg-lift pattern, from (sin, cos) of the gait clock; zero when the clock is switched off"""
    s0 = math.sin(math.pi * (.5 - cfg.swing)); s = sincos[..., 0:1]
    lift = torch.cat([(s - s0) / (1 - s0), (-s - s0) / (1 - s0)], -1).clamp(min=0)
    out = torch.zeros(sincos.shape[:-1] + (R.n,), dtype=sincos.dtype, device=sincos.device)
    pat = torch.zeros(2, R.n, dtype=sincos.dtype, device=sincos.device)
    for i, sd in enumerate(("left", "right")):
        for j, k in (("hip_pitch", -1.), ("knee", 2.), ("ankle_pitch", -1.)): pat[i, R.ix[f"{sd}_{j}"]] = k * cfg.gait_ff
    return out + lift @ pat, lift


class Env:
    def __init__(self, cfg: Cfg, device, engine="warp", rank=0, threads=2):
        self.cfg, self.dev = cfg, torch.device(device); R = self.R = Robot(); n = self.n = cfg.envs
        m = mujoco.MjModel.from_xml_path(XML); self.weight = float(m.body_subtreemass[1] * 9.81)
        assert [m.joint(i + 1).name for i in range(m.nu)] == R.names, "walk.xml and walk_meta.json do not belong together"
        P = sample_models(m, n, np.random.default_rng(cfg.seed * 1000 + rank), cfg.dr); self.sim = make_sim(engine, XML, n, self.dev, P, threads=threads)
        self.g = torch.Generator(self.dev); self.g.manual_seed(cfg.seed * 1000 + rank)
        t = lambda a, d=torch.float32: torch.as_tensor(np.asarray(a), dtype=d, device=self.dev); self.t = t
        for k in ("peak", "cont", "v0", "v_peak", "friction", "lo", "hi", "kp", "kd", "vs", "q0"): setattr(self, k, t(getattr(R, k)))
        self.act, self.act_scale = t(R.act, torch.long), t(R.act_scale)
        self.sens = {m.sensor(i).name: slice(m.sensor_adr[i], m.sensor_adr[i] + m.sensor_dim[i]) for i in range(m.nsensor)}
        self.sensor_ok = m.nsensordata
        keep = [i for i, a in enumerate(R.names) if not ("wrist" in a or "neck" in a)]; self.seen = t(keep, torch.long); self.ns = len(keep)
        self.leg = t([i for i, a in enumerate(R.names) if any(k in a for k in ("hip", "knee", "ankle", "waist"))], torch.long)
        self.quiet = t([i for i, a in enumerate(R.names) if any(k in a for k in ("hip_roll", "hip_yaw", "ankle_roll", "waist"))], torch.long)
        self.sh = t([R.ix["left_shoulder_pitch"], R.ix["right_shoulder_pitch"]], torch.long); self.hp = t([R.ix["left_hip_pitch"], R.ix["right_hip_pitch"]], torch.long)
        self.frame_dim = 11 + 2 * self.ns + R.na; self.obs_dim = HIST * self.frame_dim; self.na = R.na
        self._mirror(keep)
        extra = 3 + 1 + 2 + 2 + 6 + 1 + 1 + 3 + len(self.leg); self.priv_dim = self.frame_dim + extra
        self.mass_off = t((P["body_mass"].sum(1) - m.body_mass.sum()) / 5)[:, None]
        foot = [g for g in range(m.ngeom) if m.geom(g).name.endswith("ankle_roll_0")]; self.fric = t(P["geom_friction"][:, foot, 0].mean(1))[:, None]
        z = lambda *s: torch.zeros(n, *s, device=self.dev)
        self.a, self.a1, self.a2, self.cmd, self.phase, self.heat = z(self.na), z(self.na), z(self.na), z(3), z(1), z(R.n)
        self.target, self.target1, self.zero, self.kpm, self.kdm, self.strength = z(R.n), z(R.n), z(R.n), z(1), z(1), z(R.n)
        self.hist = z(HIST + cfg.max_obs_delay, self.frame_dim); self.adelay = torch.zeros(n, dtype=torch.long, device=self.dev); self.odelay = self.adelay.clone()
        self.age, self.t_cmd, self.t_push = (torch.zeros(n, dtype=torch.long, device=self.dev) for _ in range(3)); self.moving = z(1)
        self.tau, self.fz, self.lin_err, self.lin_v = z(R.n), z(2), z(1), z(3); self.level = cfg.cmd_start; self.auto = True; self.terms = {}
        self.reset(torch.arange(n, device=self.dev)); self.age[:] = (self.u(n) * cfg.episode_s / PDT * .9).long()

    # ---- helpers
    def u(self, *s, lo=0., hi=1.):
        return torch.rand(*s, device=self.dev, generator=self.g) * (hi - lo) + lo

    def _mirror(self, keep):
        R = self.R; pos = {j: i for i, j in enumerate(keep)}; k = [pos[R.mir[j]] for j in keep]; s = [R.mir_sign[j] for j in keep]; f = 11; ns = self.ns
        idx = list(range(11)) + [f + i for i in k] + [f + ns + i for i in k] + [f + 2 * ns + i for i in R.act_mir]
        sg = [-1, 1, -1, 1, -1, 1, 1, -1, -1, -1, -1] + s + s + list(R.act_mir_sign)
        self.fr_idx, self.fr_sg = self.t(idx, torch.long), self.t(sg); H = HIST; F = self.frame_dim
        self.obs_idx = torch.cat([self.fr_idx + h * F for h in range(H)]); self.obs_sg = self.fr_sg.repeat(H)
        self.am_idx, self.am_sg = self.t(R.act_mir, torch.long), self.t(R.act_mir_sign)
        leg = [int(i) for i in self.leg]; lp = {j: i for i, j in enumerate(leg)}
        # extra critic input: velocity 3, height 1, load 2, sole height 2, sole velocity 6, friction 1, mass 1, foot spacing 3, heat
        e = [0, 1, 2, 3, 5, 4, 7, 6, 11, 12, 13, 8, 9, 10, 14, 15, 16, 17, 18] + [19 + lp[R.mir[j]] for j in leg]
        es = [1, -1, 1, 1, 1, 1, 1, 1, 1, -1, 1, 1, -1, 1, 1, 1, -1, 1, -1] + [1] * len(leg)
        self.pr_idx = torch.cat([self.fr_idx, self.t(e, torch.long) + F]); self.pr_sg = torch.cat([self.fr_sg, self.t(es)])

    def mirror(self, obs, priv, act):
        return obs[:, self.obs_idx] * self.obs_sg, priv[:, self.pr_idx] * self.pr_sg, act[:, self.am_idx] * self.am_sg

    def S(self, k):
        return self.sim.sens[:, self.sens[k]]

    @staticmethod
    def rot_inv(q, v):
        w, u = q[:, :1], q[:, 1:]; c = torch.linalg.cross(u, v); return v - 2 * w * c + 2 * torch.linalg.cross(u, c)

    @staticmethod
    def yaw(q):
        return torch.atan2(2 * (q[:, 0] * q[:, 3] + q[:, 1] * q[:, 2]), 1 - 2 * (q[:, 2] ** 2 + q[:, 3] ** 2))

    @staticmethod
    def up_xy(q):
        """x and y of the body's own up axis in the world"""
        return torch.stack([2 * (q[:, 1] * q[:, 3] + q[:, 0] * q[:, 2]), 2 * (q[:, 2] * q[:, 3] - q[:, 0] * q[:, 1])], 1)

    # ---- episode bookkeeping
    def new_command(self, ids):
        c, k = self.cfg, len(ids); L = self.level
        x = torch.stack([self.u(k, lo=c.vx[0] * L, hi=c.vx[1] * L), self.u(k, lo=-c.vy * L, hi=c.vy * L), self.u(k, lo=-c.wz * L, hi=c.wz * L)], 1)
        x *= (self.u(k, 1) > c.p_stand); x = torch.where((x[:, :2].norm(dim=1, keepdim=True) < .08) & (x[:, 2:].abs() < .1), torch.zeros_like(x), x)
        self.cmd[ids] = x; self.t_cmd[ids] = (self.u(k, lo=3, hi=8) / PDT).long()

    def reset(self, ids):
        k = len(ids)
        if k == 0: return
        c, R, d = self.cfg, self.R, self.cfg.dr
        if self.auto: self.new_command(ids)
        q = torch.zeros(k, self.sim.nq, device=self.dev); v = torch.zeros(k, self.sim.nv, device=self.dev); yaw = self.u(k, lo=-math.pi, hi=math.pi) * (1. if self.auto else 0.)
        q[:, 2] = .785; q[:, 3] = torch.cos(yaw / 2); q[:, 6] = torch.sin(yaw / 2); q[:, 7:] = self.q0 + d * .05 * self.u(k, R.n, lo=-1)
        v[:, :2] = d * .3 * self.u(k, 2, lo=-1); v[:, 3:6] = d * .2 * self.u(k, 3, lo=-1); self.sim.set_state(ids, q, v)
        for x in (self.a, self.a1, self.a2): x[ids] = 0.
        self.heat[ids] = .3; self.phase[ids] = (self.u(k, 1) > .5).float() * math.pi - .35; self.age[ids] = 0
        self.zero[ids] = d * .02 * self.u(k, R.n, lo=-1); self.kpm[ids] = 1 + d * .15 * self.u(k, 1, lo=-1); self.kdm[ids] = 1 + d * .25 * self.u(k, 1, lo=-1)
        self.strength[ids] = 1 + d * (self.u(k, R.n, lo=.85, hi=1.05) - 1); self.adelay[ids] = (self.u(k) * (c.max_act_delay + 1)).long(); self.odelay[ids] = (self.u(k) * (c.max_obs_delay + 1)).long()
        self.t_push[ids] = (self.u(k, lo=c.push_every[0], hi=c.push_every[1]) / PDT).long(); self.target[ids] = self.q0.expand(k, -1); self.target1[ids] = self.target[ids]
        self.moving[ids] = (self.cmd[ids].abs().sum(1, keepdim=True) > 0).float()
        f = self.frame(noise=False)[ids]; self.hist[ids] = f[:, None]

    def clock(self):
        return torch.cat([torch.sin(self.phase), torch.cos(self.phase)], 1) * self.moving

    def frame(self, noise=True):
        q, v = self.sim.qpos, self.sim.qvel; g = self.rot_inv(q[:, 3:7], torch.tensor([[0., 0., -1.]], device=self.dev).expand(self.n, 3)); w = v[:, 3:6]
        jq, jv = q[:, 7:] - self.q0, v[:, 6:]
        if noise and self.cfg.noise > 0:
            k = self.cfg.noise; N = lambda x, s: x + k * s * self.u(*x.shape, lo=-1); g, w, jq, jv = N(g, .03), N(w, .15), N(jq + self.zero, .01), N(jv, .5)
        return torch.cat([w * .25, g, self.cmd, self.clock(), jq[:, self.seen], jv[:, self.seen] * .05, self.a], 1)

    def observe(self):
        """actor input: the last 3 frames, newest first, some robots seeing them 20 ms late; critic input: exact state"""
        i = self.odelay[:, None] + torch.arange(HIST, device=self.dev); o = self.hist[torch.arange(self.n, device=self.dev)[:, None], i].flatten(1)
        q = self.sim.qpos; sp = self.foot_spacing()
        p = torch.cat([self.frame(noise=False), self.lin_v, q[:, 2:3] * 5 - 3.9, self.fz / self.weight, self.S("left_pos")[:, 2:] * 10, self.S("right_pos")[:, 2:] * 10,
                       self.to_heading(self.S("left_vel")), self.to_heading(self.S("right_vel")), self.fric, self.mass_off, sp * 3, self.heat[:, self.leg]], 1)
        return o, p

    def to_heading(self, v):
        y = self.yaw(self.sim.qpos[:, 3:7]); c, s = torch.cos(y), torch.sin(y); return torch.stack([c * v[:, 0] + s * v[:, 1], -s * v[:, 0] + c * v[:, 1], v[:, 2]], 1)

    def foot_spacing(self):
        """left sole relative to right sole, in the heading frame (mirrors to: x -x, y y, z -z)"""
        return self.to_heading(self.S("left_pos") - self.S("right_pos"))

    # ---- one 20 ms step
    def step(self, a):
        c, sim = self.cfg, self.sim; a = a.clamp(-6, 6); self.a2, self.a1, self.a = self.a1, self.a, a.clone(); self.target1 = self.target.clone()
        self.phase = torch.remainder(self.phase + 2 * math.pi * PDT / c.period, 2 * math.pi); ref, lift = gait_reference(self.R, c, self.clock())
        t = self.q0 + ref; t = t.index_add(1, self.act, a * self.act_scale); self.target = t.clamp(self.lo, self.hi)
        self.t_push -= 1; hit = self.t_push <= 0
        if c.push > 0:
            ang = self.u(self.n, lo=0, hi=2 * math.pi); p = self.u(self.n) * c.push * hit; kick = torch.zeros_like(sim.qvel); kick[:, 0], kick[:, 1] = p * torch.cos(ang), p * torch.sin(ang)
            kick[:, 3:6] = .5 * c.push * self.u(self.n, 3, lo=-1) * hit[:, None]
            if hit.any(): sim.set_state(torch.arange(self.n, device=self.dev), sim.qpos.clone(), sim.qvel + kick)
            self.t_push = torch.where(hit, (self.u(self.n, lo=c.push_every[0], hi=c.push_every[1]) / PDT).long(), self.t_push)
        tq = 0.; fz = 0.
        for s in range(SUB):
            jq, jv = sim.qpos[:, 7:], sim.qvel[:, 6:]; tg = torch.where((s < self.adelay)[:, None], self.target1, self.target)
            tau = self.kp * self.kpm * (tg - jq - self.zero) - self.kd * self.kdm * jv
            lim = self.strength * self.peak * ((self.v0 - torch.sign(tau) * jv) / (self.v0 - self.v_peak)).clamp(0, 1); tau = torch.maximum(torch.minimum(tau, lim), -lim)
            sim.step(tau - self.friction * torch.tanh(jv / self.vs)); self.tau = tau; tq = tq + tau ** 2 / SUB; fz = fz + torch.cat([self.S("left_touch"), self.S("right_touch")], 1) / SUB
        self.fz = fz; self.heat = self.heat + PDT / c.heat_tau * (tq / self.cont ** 2 - self.heat); self.tq = tq
        self.age += 1; r, fell = self.reward(lift, tq); late = self.age >= int(c.episode_s / PDT)
        self.t_cmd -= 1
        if self.auto:
            ids = (self.t_cmd <= 0).nonzero()[:, 0]
            if len(ids): self.new_command(ids)
        self.moving = (self.cmd.abs().sum(1, keepdim=True) > 0).float()
        self.hist = torch.cat([self.frame()[:, None], self.hist[:, :-1]], 1)
        return r, fell, late & ~fell

    def reward(self, lift, tq):
        c, q, v = self.cfg, self.sim.qpos, self.sim.qvel; vb = self.to_heading(v[:, :3]); self.lin_v = vb; w = v[:, 3:6]
        up, ut = self.up_xy(q[:, 3:7]), self.up_xy(self.S("torso_quat")); cosp = 1 - 2 * (q[:, 4] ** 2 + q[:, 5] ** 2)
        el = ((self.cmd[:, :2] - vb[:, :2]) ** 2).sum(1); ey = (self.cmd[:, 2] - w[:, 2]) ** 2; self.lin_err = el.sqrt()
        air = lift > 0; con = self.fz > 25.; z = torch.cat([self.S("left_pos")[:, 2:], self.S("right_pos")[:, 2:]], 1)
        vf = torch.stack([self.S("left_vel"), self.S("right_vel")], 1); fq = [self.up_xy(self.S(s + "_quat")) for s in ("left", "right")]
        jq = q[:, 7:]; dq = jq - self.q0; lat = self.foot_spacing()[:, 1]; mid = (self.lo + self.hi) / 2; half = (self.hi - self.lo) / 2; sq = lambda x: (x ** 2).sum(1)
        T = dict(
            lin=c.w_lin * torch.exp(-el / .15), yaw=c.w_yaw * torch.exp(-ey / .2), alive=torch.full_like(el, c.w_alive),
            contact=c.w_contact * ((con != air).float().mean(1) * 2 - 1), swing=c.w_swing * (torch.exp(-(z - c.lift * lift) ** 2 / .0015) * air).sum(1),
            slip=-c.w_slip * (vf[..., :2].norm(dim=2) * con).sum(1), flat=-c.w_flat * (sq(fq[0]) + sq(fq[1])),
            up=-c.w_up * (sq(up) + sq(ut)), height=-c.w_height * (q[:, 2] - .775) ** 2, vz=-c.w_vz * v[:, 2] ** 2, wxy=-c.w_wxy * sq(w[:, :2]),
            torque=-c.w_torque * (tq / self.peak ** 2)[:, self.leg].sum(1), heat=-c.w_heat * (self.heat - 1).clamp(0, 4).sum(1),
            rate=-c.w_rate * (sq(self.a - self.a1) + .3 * sq(self.a - 2 * self.a1 + self.a2)), limit=-c.w_limit * ((jq - mid).abs() - .95 * half).clamp(min=0).sum(1),
            pose=-c.w_pose * sq(dq[:, self.quiet]), arm=-c.w_arm * sq(dq[:, self.sh] - .5 * (dq[:, self.hp])),
            feet=-c.w_feet * ((.15 - lat).clamp(min=0) + (lat - .32).clamp(min=0)), impact=-c.w_impact * (self.fz / self.weight - 1.6).clamp(0, 3).sum(1))
        self.terms = T; r = sum(T.values()) * PDT; r = r.clamp(min=-.04)
        fell = (q[:, 2] < .45) | (cosp < .6) | (sq(ut) > .7) | ~torch.isfinite(r)
        return torch.where(fell, torch.full_like(r, -c.fall), r), fell
