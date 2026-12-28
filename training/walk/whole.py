"""Task whole: the cup job learned on the standing robot. All 30 body joints, the 16-joint hand and the cup are simulated; the balance is kept by
the trained whole-body controller (task body), which is not changed. The network learned here moves the right arm and hand, as in task cup, so it
meets what it will meet later: an upper body that sways, turns and gives way when the hand pushes.

Episodes start from saved states in which the robot stands and has raised its arm; they are made once at the start (bank).
"""
import math, os
import mujoco, numpy as np, torch
from walk.body import ARM_SPEED, BodyRobot, H0, base_pose
from walk.cfg import Cfg
from walk.cup import NA, NH, SUB, CupEnv, CupRobot, MjSim
from walk.cup_plan import PDT, PX, PY, READY, RISE
from walk.jobs import JOBS, STAND, STAND_Z, axis_quat, done

LEAD, EARLY = 200, 40; REST_L = (0, .12, .15, -.30, .98, 0, 0); KY = .025


def rot(q):
    w, x, y, z = q.unbind(1); return torch.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


class Frozen:
    """a trained network, only used"""
    def __init__(self, path, dev):
        k = torch.load(path, map_location=dev, weights_only=True); s = k["net"]; self.mu, self.iv = s["no.mean"], 1 / (s["no.var"] + 1e-4).sqrt(); self.L = [(s[f"pi.{i}.weight"].T, s[f"pi.{i}.bias"]) for i in sorted({int(a.split(".")[1]) for a in s if a.startswith("pi.")})]

    def __call__(self, o):
        x = ((o - self.mu) * self.iv).clamp(-8, 8)
        for i, (W, b) in enumerate(self.L):
            x = x @ W + b
            if i < len(self.L) - 1: x = torch.nn.functional.elu(x)
        return x


class WholeEnv(CupEnv):
    def __init__(self, cfg: Cfg, device, engine="warp", rank=0, threads=2, plans=None):
        self.cfg, self.dev, self.R, self.n, self.na = cfg, torch.device(device), CupRobot(), cfg.envs, NA; n = self.n; I = self.R.info; B = self.B = BodyRobot(); t = self.t = lambda a, d=torch.float32: torch.as_tensor(np.asarray(a), dtype=d, device=self.dev); L = torch.long
        job = self.job = JOBS[cfg.job]; WXML = job["xml"]; Z = np.load(job["lib"]); self.plans, self.rise = t(Z["plans"]), t(Z["rise"]); self.len = self.plans.shape[1] - 11; m = mujoco.MjModel.from_xml_path(WXML); rng = np.random.default_rng(cfg.seed * 1000 + rank); dr = cfg.dr; cup = m.body("cup").id; hand = m.body("hand").id
        P = dict(body_mass=np.repeat(m.body_mass[None], n, 0), geom_friction=np.repeat(m.geom_friction[None], n, 0), dof_armature=np.repeat(m.dof_armature[None], n, 0)); P["body_mass"] *= 1 + dr * rng.uniform(-.03, .03, P["body_mass"].shape)
        m0 = job["mass"]; P["body_mass"][:, cup] = m0[1] + dr * (rng.uniform(m0[0], m0[2], n) - m0[1]); self.mu = .5 + dr * (rng.uniform(.3, .9, n) - .5); P["geom_friction"][:, m.geom_bodyid >= hand, 0] *= (self.mu / .5)[:, None]; P["dof_armature"][:, 6:m.nv - 6] *= 1 + dr * rng.uniform(-.15, .15, (n, m.nv - 12)); self.load = t(np.stack([P["body_mass"][:, cup] / m0[1] - 1, self.mu * 2 - 1], 1))
        if engine == "warp":
            from walk.sim import WarpSim
            s = self.sim = WarpSim(WXML, n, self.dev, P, nconmax=150, njmax=950); s.bias = s._t(s.wd.qfrc_bias); s.xpos = s._t(s.wd.xpos); s.xquat = s._t(s.wd.xquat)
        else: self.sim = MjSim(WXML, n, self.dev, P)
        self.g = torch.Generator(self.dev); self.g.manual_seed(cfg.seed * 1000 + rank); J = lambda k: m.joint(k).id; self.w, self.tr = m.body("right_wrist_side").id, m.body("waist_pitch").id; self.cu, self.cv = int(m.jnt_qposadr[J("cup")]), int(m.jnt_dofadr[J("cup")])
        self.bq, self.bv, self.ba = (t(x, L) for x in ([m.jnt_qposadr[J(k)] for k in B.names], [m.jnt_dofadr[J(k)] for k in B.names], [m.actuator(k).id for k in B.names])); self.ha = t([m.actuator(f"m{i}").id for i in range(16)], L); jh = [m.actuator_trnid[a, 0] for a in self.ha.tolist()]
        self.hq, self.hv = t([m.jnt_qposadr[j] for j in jh], L), t([m.jnt_dofadr[j] for j in jh], L); self.hlo, self.hhi = t([m.jnt_range[j][0] for j in jh]), t([m.jnt_range[j][1] for j in jh]); self.larm, self.rarm = t(B.arm[0], L), t(B.arm[1], L); self.arms = t(B.arm.ravel(), L); self.ia, self.iv = self.bq[self.rarm], self.bv[self.rarm]; self.nu = m.nu
        self.see = t([i for i, a in enumerate(B.names) if "neck" not in a], L); self.act = t(B.act, L); self.bs = t(B.act_scale); self.q0, self.bkp, self.bkd, self.bpk, self.v0, self.vp, self.fr, self.vs, self.blo, self.bhi, self.hang = (t(x) for x in (B.q0, B.kp, B.kd, B.peak, B.v0, B.v_peak, B.friction, B.vs, B.lo, B.hi, B.hang)); self.fr[self.rarm] = 0.
        self.kp, self.kd, self.peak, self.cont = (t(I[k]) for k in ("kp", "kd", "peak", "cont")); self.wt = t([I["wrist"][k] for k in ("pitch_peak", "side_peak", "pitch_cont", "side_cont")]); self.wd = t(np.deg2rad(I["wrist"]["deg"])); self.wmax = math.radians(62.); self.alo, self.ahi = t([j["lo"] for j in I["arm"]]), t([j["hi"] for j in I["arm"]]); self.flip = t([-1., 1., -1.]); q0 = [axis_quat(p[0, 30:33]) for p in Z["plans"]]; self.oq = t(np.array(q0)); self.stand = t(STAND[:2]); self.moc = cfg.job == "plate"; self.mid = int(m.body("stand").mocapid[0]) if self.moc else 0; self.ready = t(READY); self.restl = t(REST_L); self.sp = t(ARM_SPEED) * PDT * .5; self.iy, self.ir = B.ix["waist_yaw"], B.ix["waist_roll"]
        self.body = Frozen(cfg.body_policy, self.dev); self.scale = t([cfg.cup_arm] * 7 + [cfg.cup_hand] * NH); self.leg = torch.arange(7, device=self.dev); self.obs_dim = 7 + 7 + 16 + 7 + 16 + 7 + 2 + 6 + 6 + 6 + 2 + NA; self.priv_dim = self.obs_dim + 6 + 6 + 3 + 2 + 6 + 16
        z = lambda *k: torch.zeros(n, *k, device=self.dev); Li = lambda: torch.zeros(n, dtype=L, device=self.dev)
        self.a, self.a1, self.heat, self.lin_err, self.kpm, self.kdm, self.seen, self.seen1 = z(NA), z(NA), z(7), z(), z(1) + 1, z(1) + 1, z(3), z(3); self.pl, self.age, self.hold, self.adelay = Li(), Li(), Li(), Li(); self.off = z(4)
        self.target = z(23); self.target1 = z(23); self.level = cfg.cmd_start; self.terms = {}; self.fixed = None; self.done_ok = z()
        # what belongs to the balance: history of its inputs, its last output, command, slow corrections, left arm goal, joint sensor error
        self.S = dict(H=z(3, len(self.see) * 2 + 6 + 7 + 14 + B.na), ba=z(B.na), cmd=z(2), slow=z(4), al=z(7), z30=z(B.n)); self.bank = []; self.make_bank(cfg.bank); self.reset(torch.arange(n, device=self.dev)); self.hold[:] = (self.u(n) * self.len).long()

    # ---------- state of the balance
    def torso(self):
        R = rot(self.sim.xquat[:, self.tr]); return torch.stack([self.sim.xpos[:, self.tr, 2], torch.asin(R[:, 0, 2].clamp(-1, 1))], 1)

    def basev(self): v = self.sim.qvel; return torch.stack([v[:, 0], v[:, 1], v[:, 2], v[:, 4]], 1) * 2
    @property
    def zero(self): return self.S["z30"][:, self.rarm]

    def frame(self, ar):
        S = self.S; d = self.level * self.cfg.noise; N = lambda x, s: x + d * s * self.u(*x.shape, lo=-1); q, v = self.sim.qpos, self.sim.qvel; g = -rot(q[:, 3:7])[:, 2]; jq = q[:, self.bq] - self.q0 + S["z30"]; jq[:, self.iy] -= S["slow"][:, 2]; jq[:, self.ir] -= S["slow"][:, 3]; o = torch.zeros(self.n, 1, device=self.dev)
        return torch.cat([N(v[:, 3:6], .1) * .25, N(g, .02), o, o, o, (S["cmd"][:, :1] - H0) * 4, S["cmd"][:, 1:], o, o, N(jq, .01)[:, self.see], N(v[:, self.bv], .3)[:, self.see] * .05, S["al"] - self.hang[0], ar - self.hang[1], S["ba"]], 1)

    def drive(self, r0, r5, arm, hand, arm1, hand1, kpm, kdm):
        """one 20 ms step: balance network, then four steps of the joint loop. arm, hand: goals of the right side"""
        S, s = self.S, self.sim; R = rot(s.xquat[:, self.tr]); tz = s.xpos[:, self.tr, 2]; tl = torch.asin(R[:, 0, 2].clamp(-1, 1)); yaw = torch.atan2(R[:, 1, 0], R[:, 0, 0]); roll = torch.asin(R[:, 2, 1].clamp(-1, 1)); w = S["slow"]
        w[:, 0] = (w[:, 0] + .03 * (r0[:, 2] - tz)).clamp(-.04, .04); w[:, 1] = (w[:, 1] + .03 * (r0[:, 3] - tl)).clamp(-.15, .15); w[:, 2] = (w[:, 2] - KY * yaw).clamp(-.35, .35); w[:, 3] = (w[:, 3] - KY * .5 * roll).clamp(-.1, .1)
        want = torch.stack([(r5[:, 2] - .162 * torch.cos(r5[:, 3] / 2) + w[:, 0]).clamp(.55, .785), (r5[:, 3] + w[:, 1]).clamp(-.1, .9)], 1); S["cmd"] = S["cmd"] + torch.maximum(torch.minimum(want - S["cmd"], self.t([.0055, .018])), -self.t([.0055, .018]))
        S["ba"] = self.body(S["H"].flatten(1)).clamp(-6, 6); g = base_pose(self.B, S["cmd"][:, 0], S["cmd"][:, 1], self.q0.repeat(self.n, 1)); g[:, self.act] += S["ba"] * self.bs; g[:, self.iy] += w[:, 2]; g[:, self.ir] += w[:, 3]; S["al"] = S["al"] + torch.maximum(torch.minimum(self.restl - S["al"], self.sp), -self.sp); g[:, self.larm] = S["al"]; g1 = g.clone(); g[:, self.rarm] = arm; g1[:, self.rarm] = arm1
        g, g1 = (torch.maximum(torch.minimum(x, self.bhi), self.blo) for x in (g, g1)); pk, self.ct = self.limits(); kp, kd = self.bkp.repeat(self.n, 1), self.bkd.repeat(self.n, 1); kp[:, self.rarm] *= kpm; kd[:, self.rarm] *= kdm; peak = self.bpk.repeat(self.n, 1); peak[:, self.rarm] = pk; tq = 0.
        for k in range(SUB):
            late = (k < self.adelay)[:, None]; G = torch.where(late, g1, g); q, v = s.qpos[:, self.bq], s.qvel[:, self.bv]; tau = kp * (G - q - S["z30"]) - kd * v; tau[:, self.arms] += s.bias[:, self.bv[self.arms]]; lim = peak * ((self.v0 - torch.sign(tau) * v) / (self.v0 - self.vp)).clamp(0, 1); tau = torch.maximum(torch.minimum(tau, lim), -lim); c = torch.zeros(self.n, self.nu, device=self.dev); c[:, self.ba] = tau - self.fr * torch.tanh(v / self.vs); c[:, self.ha] = torch.where(late, hand1, hand); s.step(c); tq = tq + tau[:, self.rarm] ** 2 / SUB
        S["H"] = torch.cat([self.frame(arm)[:, None], S["H"][:, :2]], 1); return tq

    # ---------- starts
    def make_bank(self, rounds):
        """robots that stand in front of the bench with the arm raised, ready to reach: each world makes its own"""
        n = self.n; lv, self.level = self.level, 1.; d = self.cfg.dr; al = torch.arange(n, device=self.dev); S = self.S
        for _ in range(rounds):
            pl = (self.u(n) * len(self.plans)).long() if self.fixed is None else self.fixed; T0 = self.plans[pl, 0]; U = lambda *k: self.u(n, *k, lo=-1); q = torch.zeros(n, self.sim.nq, device=self.dev); q[:, 0:2] = self.t([PX, PY]) + d * .015 * U(2); q[:, 2] = .785; q[:, 3] = 1; q[:, self.bq] = self.q0; q[:, self.ia] = self.ready; hand = T0[:, 11:27]; q[:, self.hq] = hand; c = self.cu; y = U() * math.pi / 2
            q[:, c:c + 2] = T0[:, 27:29] + d * self.cfg.cup_off * U(2); q[:, c + 2] = T0[:, 29] + .0005; o = self.oq[pl]; C_, S_ = torch.cos(y), torch.sin(y); q[:, c + 3:c + 7] = torch.stack([o[:, 0] * C_ - o[:, 3] * S_, o[:, 1] * C_ + o[:, 2] * S_, o[:, 2] * C_ - o[:, 1] * S_, o[:, 3] * C_ + o[:, 0] * S_], 1); mp_ = torch.cat([q[:, c:c + 2] + self.stand, torch.full((n, 1), STAND_Z, device=self.dev)], 1); self.moc and self.sim.set_mocap(al, mp_, self.mid); self.sim.set_state(al, q, torch.zeros(n, self.sim.nv, device=self.dev)); S["z30"] = d * .01 * U(self.B.n); S["ba"] = S["ba"] * 0; S["cmd"] = self.t([H0, 0.]).repeat(n, 1); S["slow"] = S["slow"] * 0; S["al"] = self.hang[0].repeat(n, 1); S["H"] = self.frame(self.ready.repeat(n, 1))[:, None].repeat(1, 3, 1)
            a1 = self.ready.repeat(n, 1); r5 = self.plans[pl, 5]; one = torch.ones(n, 1, device=self.dev); self.adelay[:] = 0
            for t in range(LEAD - EARLY): arm = torch.maximum(torch.minimum(self.rise[pl, min(max(t - 30, 0), RISE)], self.ahi - .02), self.alo + .02); self.drive(T0, r5, arm, hand, a1, hand, one, one); a1 = arm
            ok = (self.sim.qpos[:, 2] > .5) & ((self.sim.qpos[:, c:c + 3] - T0[:, 27:30]).norm(dim=1) < .06); self.bank.append(dict(mp=mp_, pl=pl.clone(), q=self.sim.qpos.clone(), v=self.sim.qvel.clone(), x=[self.sim.xpos.clone(), self.sim.xquat.clone(), self.sim.bias.clone()], ok=ok, S={k: x.clone() for k, x in S.items()}))
        self.level = lv; self.bq_ = torch.stack([b["q"] for b in self.bank]); self.bv_ = torch.stack([b["v"] for b in self.bank]); self.bmp = torch.stack([b["mp"] for b in self.bank]); self.bpl = torch.stack([b["pl"] for b in self.bank]); self.bok = torch.stack([b["ok"] for b in self.bank]); self.bS = {k: torch.stack([b["S"][k] for b in self.bank]) for k in S}; self.bx = [torch.stack([b["x"][i] for b in self.bank]) for i in range(3)]; self.bank = []; print(f"# starts: {int(self.bok.sum())} of {self.bok.numel()} usable", flush=True)

    def reset(self, ids):
        k = len(ids)
        if k == 0: return
        d = self.cfg.dr * self.level; U = lambda *s: self.u(k, *s, lo=-1); w = self.bok[:, ids].float() + 1e-6; j = torch.multinomial(w.T, 1, generator=self.g)[:, 0]; self.pl[ids] = self.bpl[j, ids]; self.moc and self.sim.set_mocap(ids, self.bmp[j, ids], self.mid); self.sim.set_state(ids, self.bq_[j, ids], self.bv_[j, ids])
        for x, b in zip((self.sim.xpos, self.sim.xquat, self.sim.bias), self.bx): x[ids] = b[j, ids]                 # the GPU engine refreshes these only with the next step
        for a, x in self.S.items(): x[ids] = self.bS[a][j, ids]
        self.age[ids] = 0; self.hold[ids] = 5 + (self.u(k) * (EARLY - 4)).long(); r = self.ref()[ids]
        for x in (self.a, self.a1): x[ids] = 0.
        self.heat[ids] = .2; self.kpm[ids] = 1 + d * .15 * U(1); self.kdm[ids] = 1 + d * .2 * U(1); self.seen[ids] = d * .006 * U(3); self.seen1[ids] = d * .006 * U(3); self.adelay[ids] = (self.u(k) * 4).long(); self.target[ids] = r[:, 4:27]; self.target1[ids] = r[:, 4:27]; self.done_ok[ids] = 0.

    def step(self, a):
        a = a.clamp(-5, 5); self.a1, self.a = self.a, a.clone(); self.target1 = self.target; r = self.ref(1); t = r[:, 4:27] + a * self.scale; t = torch.cat([torch.maximum(torch.minimum(t[:, :7], self.ahi), self.alo), torch.maximum(torch.minimum(t[:, 7:], self.hhi), self.hlo)], 1); x = (t[:, 5].abs() + 1.2 * t[:, 6].abs()).clamp(min=1e-6); t[:, 5:7] = t[:, 5:7] * (self.wmax / x).clamp(max=1)[:, None]; self.target = t
        r0, r5 = self.ref(), self.ref(5); tq = self.drive(r0, r5, t[:, :7], t[:, 7:], self.target1[:, :7], self.target1[:, 7:], self.kpm, self.kdm); self.age += 1; self.heat = self.heat + PDT / self.cfg.heat_tau * (tq / self.ct ** 2 - self.heat)
        e = self.sim.xpos[:, self.tr] - self.ref()[:, :3]; self.off[:, :3] = e * .3; x, lost, late = self.reward(tq, job=self.cfg.job, low=self.job["low"]); push = (e[:, :2].norm(dim=1) - .03).clamp(0, .2); self.terms["push"] = -4 * push; fell = self.sim.qpos[:, 2] < .4
        return torch.where(lost | fell, torch.full_like(x, -2.), x - 4 * push * PDT), lost | fell, late & ~fell
