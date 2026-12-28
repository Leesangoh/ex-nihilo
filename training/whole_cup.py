#!/usr/bin/env python3
"""The two trained controllers in one body, on ordinary MuJoCo: legs and waist keep the balance, squat and lean (task body);
the right arm and its 16-joint hand take the cup and set it in the rack (task cup). Nothing is held up or moved by script.

    python whole_cup.py --body body_controller.pt --cup runs/cup1/latest.pt --trials 32
"""
import argparse, json, math, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mujoco, numpy as np
from walk.body import BodyRobot, H0, XML2, base_pose, ARM_SPEED
from walk.cup_plan import META, PX, PY, READY, RISE
from walk.cfg import Cfg
from walk.jobs import JOBS, STAND, STAND_Z, axis_quat, done
DT, SUB, PDT, LEAD = .005, 4, .02, 200; REST_L = np.array([0, .12, .15, -.30, .98, 0, 0])                       # LEAD: steps to raise the arm from hanging to the first pose of the plan
I = json.load(open(META)); KY = float(os.environ.get('KY', .025))


def save_xml(s, name):
    """the joined model as one file for training (attaching two parts of the same file repeats its default classes: keep the first of each)"""
    import xml.etree.ElementTree as ET
    t = ET.fromstring(s.to_xml()); d = t.find("default"); seen = set()
    for c in list(d.findall("default")):
        if c.get("class") in seen: d.remove(c)
        seen.add(c.get("class"))
    ET.ElementTree(t).write(os.path.join(os.path.dirname(XML2), name))


def build(save=False, job="cup"):
    s = mujoco.MjSpec.from_file(XML2); c = mujoco.MjSpec.from_file(JOBS[job]["part"]); mujoco.set_mju_user_warning(lambda _: None) if hasattr(mujoco, "set_mju_user_warning") else None; w = s.body("right_wrist_side")
    for g in s.geoms:
        g.conaffinity = 8 if g.name != "floor" else 0
        if g.name == "floor": g.contype = 12
        elif not g.name.startswith("right_shoulder"): g.conaffinity = 12                                        # legs, body and arms touch bench and rack too
    for p in list(s.pairs):
        if "right_wrist_side" in p.geomname1 + p.geomname2: s.delete(p)
    for g in list(w.geoms): s.delete(g)
    b = c.body("wrist_side"); w.mass, w.ipos, w.iquat, w.inertia, w.fullinertia = b.mass, b.ipos, b.iquat, b.inertia, b.fullinertia; w.explicitinertial = True
    for g in c.worldbody.geoms:
        if g.name: s.worldbody.add_geom(name=g.name, type=g.type, size=g.size, **(dict(fromto=g.fromto) if g.type == mujoco.mjtGeom.mjGEOM_CAPSULE else dict(pos=g.pos)), contype=4, conaffinity=0, condim=3, friction=g.friction, rgba=g.rgba, solref=g.solref, solimp=g.solimp)
    h = c.body("hand"); f = w.add_frame(); f.attach_body(h, "", ""); s.worldbody.add_frame().attach_body(c.body("cup"), "", "")
    if job == "plate":
        s.worldbody.add_frame().attach_body(c.body("stand"), "", "")
        for g in s.geoms:
            if g.name.startswith("pl_"): g.contype = 10                                                     # the plate can also bump into legs, body and arms
    s.option.impratio = 4; s.option.iterations = 20; s.memory = 2 ** 25; m = s.compile(); save_xml(s, JOBS[job]["xml"]) if save else None; return m


class Net:
    def __init__(self, sd):
        self.mu, self.iv = sd["no.mean"].numpy(), 1 / np.sqrt(sd["no.var"].numpy() + 1e-4); ks = sorted({int(k.split(".")[1]) for k in sd if k.startswith("pi.")}); self.L = [(sd[f"pi.{k}.weight"].numpy(), sd[f"pi.{k}.bias"].numpy()) for k in ks]

    def __call__(self, o):
        x = np.clip((o - self.mu) * self.iv, -8, 8)
        for i, (W, b) in enumerate(self.L): x = W @ x + b; x = x if i == len(self.L) - 1 else np.where(x > 0, x, np.expm1(np.minimum(x, 0)))
        return x


class Whole:
    def __init__(self, body, cup, job="cup"):
        import torch; torch.set_num_threads(1); self.torch = torch; b = torch.load(body, map_location="cpu", weights_only=True); self.bn, self.bc = Net(b["net"]), Cfg().update(b["cfg"]); self.cn = None
        if cup: k = torch.load(cup, map_location="cpu", weights_only=True); self.cn, self.cc = Net(k["net"]), Cfg().update(k["cfg"])
        else: self.cc = Cfg()
        self.R = BodyRobot(); m = self.m = build(job=job); self.job = job; self.let = JOBS[job]["let"]; Z = np.load(JOBS[job]["lib"]); self.plans, self.rise = Z["plans"], Z["rise"]; self.seen = [i for i, a in enumerate(self.R.names) if "neck" not in a]; J = lambda n: m.joint(n).id; self.bq = np.array([m.jnt_qposadr[J(n)] for n in self.R.names]); self.bv = np.array([m.jnt_dofadr[J(n)] for n in self.R.names]); self.ba = np.array([m.actuator(n).id for n in self.R.names])
        self.ha = np.array([m.actuator(f"m{i}").id for i in range(16)]); jh = [m.actuator_trnid[a, 0] for a in self.ha]; self.hq = np.array([m.jnt_qposadr[j] for j in jh]); self.hr = m.jnt_range[jh]; self.cq, self.cv = int(m.jnt_qposadr[J("cup")]), int(m.jnt_dofadr[J("cup")]); self.w, self.tr = m.body("right_wrist_side").id, m.body("waist_pitch").id
        self.rarm = self.R.arm[1]; self.base = {k: getattr(m, k).copy() for k in ("body_mass", "body_inertia", "geom_friction")}; self.peak = np.array(I["peak"], float); self.lo, self.hi = np.array([j["lo"] for j in I["arm"]]), np.array([j["hi"] for j in I["arm"]])

    def base_ref(self, h, lean):
        t = self.torch; return base_pose(self.R, t.tensor(float(h)), t.tensor(float(lean)), t.tensor(self.R.q0, dtype=t.float32)).numpy().astype(float)

    def run(self, plan, seed=0, rough=1., cup_off=.015, keep=False, tail=60):
        m, R, r = self.m, self.R, np.random.default_rng([seed, plan]); P = self.plans[plan].astype(float); n = len(P) - 11; U = lambda s, *k: s * rough * r.uniform(-1, 1, k or None)
        for k, v in self.base.items(): getattr(m, k)[:] = v
        c = m.body("cup").id; m0 = JOBS[self.job]["mass"]; f = (m0[1] + rough * (r.uniform(m0[0], m0[2]) - m0[1])) / m.body_mass[c]; m.body_mass[c] *= f; m.body_inertia[c] *= f; mu = .5 + rough * (r.uniform(.3, .9) - .5); m.geom_friction[m.geom_bodyid >= m.body("hand").id, 0] *= mu / .5; d = mujoco.MjData(m); mujoco.mj_setConst(m, d); mujoco.mj_resetData(m, d)
        d.qpos[:7] = [PX + U(.015), PY + U(.015), .785, 1, 0, 0, 0]; d.qpos[self.bq] = R.q0; d.qpos[self.bq[self.rarm]] = READY; open_ = P[0, 11:27].copy(); d.qpos[self.hq] = open_; q = self.cq; yaw = r.uniform(-3, 3); d.qpos[q:q + 7] = [P[0, 27] + U(cup_off), P[0, 28] + U(cup_off), P[0, 29] + .001, *axis_quat(P[0, 30:33], yaw)]
        if self.job == "plate": d.mocap_pos[m.body("stand").mocapid[0]] = [*(d.qpos[q:q + 2] + STAND[:2]), STAND_Z]
        mujoco.mj_forward(m, d)
        zero = U(.01, R.n); s1, s2 = U(.004, 3), U(.004, 3); phase = -.35; a = np.zeros(R.na); ca = np.zeros(23); c0 = None; fast = [0., 0.]; at = R.hang.copy(); at[1] = READY; cmd = np.array([0, 0, 0, H0, 0.]); path = []; up = True; tgt = R.q0.copy(); tgt[self.rarm] = READY; F = np.array([-1., 1., -1.]); eh = el = ey = er = 0.; errs = []; T = LEAD + n + tail; hold = np.zeros(R.n); sp = np.array(ARM_SPEED) * PDT * .5

        def frame():
            w, x, y, z = d.qpos[3:7]; g = -np.array([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]); jq = d.qpos[self.bq] - R.q0; jq[R.ix['waist_yaw']] -= ey; jq[R.ix['waist_roll']] -= er; jv = d.qvel[self.bv]; return np.concatenate([(d.qvel[3:6] + U(.1, 3)) * .25, g + U(.02, 3), [0, 0, 0, (cmd[3] - H0) * 4, cmd[4], 0, 0], (jq + zero + U(.01, R.n))[self.seen], (jv + U(.3, R.n))[self.seen] * .05, (at - R.hang).ravel(), a])
        H = [frame()] * 3; hand = open_.copy(); aim = READY.copy()
        for t in range(T):
            i = min(max(t - LEAD, 0), n - 1 + 0); p, p1, p8 = P[i], P[min(i + 1, len(P) - 1)], P[min(i + 8, len(P) - 1)]; pb = P[min(i + 5, len(P) - 1)]; X = d.body(self.tr); tl = math.asin(np.clip(X.xmat[2], -1, 1)); wh, wl = pb[2], pb[3]
            # what the controller of legs and waist is asked for: height and lean of the plan, plus a slow correction of what is still missing
            eh = np.clip(eh + .03 * (p[2] - X.xpos[2]), -.04, .04); el = np.clip(el + .03 * (p[3] - tl), -.15, .15); want = [wh - .162 * math.cos(wl / 2) + eh, wl + el]; cmd[3] += np.clip(np.clip(want[0], .55, .785) - cmd[3], -.0055, .0055); cmd[4] += np.clip(np.clip(want[1], -.1, .9) - cmd[4], -.018, .018)
            a = np.clip(self.bn(np.concatenate(H)), -6, 6); ref = self.base_ref(cmd[3], cmd[4]); ref[R.act] += a * R.act_scale; Xm = X.xmat.reshape(3, 3); yw = math.atan2(Xm[1, 0], Xm[0, 0]); rl = math.asin(np.clip(Xm[2, 1], -1, 1)); ey = np.clip(ey - KY * yw, -.35, .35); er = np.clip(er - KY * .5 * rl, -.1, .1); ref[R.ix['waist_yaw']] += ey; ref[R.ix['waist_roll']] += er      # face the bench
            if t < LEAD - 40: aim = np.clip(self.rise[plan][min(max(t - 30, 0), RISE)].astype(float), self.lo + .02, self.hi - .02)
            else:
                w, x, y, z = d.xquat[self.w]; Q = np.zeros(9); mujoco.mju_quat2Mat(Q, d.xquat[self.w]); Q = Q.reshape(3, 3) * F; h = d.xpos[self.w]; cq = d.qpos[q:q + 7]; M = np.zeros(9); mujoco.mju_quat2Mat(M, cq[3:]); ax = M.reshape(3, 3)[:, 2]; L = lambda v: Q.T @ v; aq = d.qpos[self.bq[self.rarm]]; av = d.qvel[self.bv[self.rarm]]; ph = i / n * 2 * math.pi
                o = np.concatenate([aq + zero[self.rarm] + U(.005, 7), (av + U(.2, 7)) * .2, d.qpos[self.hq] + U(.02, 16), (p[4:11] - aq) * 4, p[11:27], (p8[4:11] - p[4:11]) * 4, [(X.xpos[2] - p[2]) * 10, (tl - p[3]) * 10], (L(cq[:3] - h) + s1 + U(.003, 3)) * 8, L(ax) + U(.03, 3), (L(p[27:30] - h) + s2 + U(.003, 3)) * 8, L(p[30:33]), (L(p8[27:30] - h) + s2 + U(.003, 3)) * 8, L(p8[30:33]), [math.sin(ph), math.cos(ph)], ca])
                ca = np.clip(self.cn(o), -5, 5) if self.cn else ca * 0
                if self.let and i >= self.let[0]:                      # letting go: the learned correction stays as it is, then fades, so the hand leaves along the plan and does not whip away
                    c0 = ca.copy() if c0 is None else c0; fade = np.clip(1 - (i - self.let[1]) / 50, 0, 1); ca = np.concatenate([c0[:7] * fade, ca[7:] if i < self.let[1] else c0[7:] * fade])
                aim = np.clip(p1[4:11] + ca[:7] * self.cc.cup_arm, self.lo, self.hi); hand = np.clip(p1[11:27] + ca[7:] * self.cc.cup_hand, self.hr[:, 0], self.hr[:, 1])
                if t > LEAD: errs.append([*(X.xpos - p[:3]) * 1000, math.degrees(tl - p[3]), math.degrees(yw)])
            x = max(abs(aim[5]) + 1.2 * abs(aim[6]), 1e-6); aim[5:7] *= min(1., math.radians(62) / x)                # what the two wrist rods can reach
            at = np.array([at[0] + np.clip(REST_L - at[0], -sp, sp), aim]); ref[R.arm.ravel()] = at.ravel(); tgt = np.clip(ref, R.lo, R.hi); hold[:] = 0
            for s in range(SUB):
                hold[R.arm.ravel()] = d.qfrc_bias[self.bv[R.arm.ravel()]]; jq, jv = d.qpos[self.bq], d.qvel[self.bv]; tau = R.kp * (tgt - jq - zero) - R.kd * jv + hold; lim = R.peak * np.clip((R.v0 - np.sign(tau) * jv) / (R.v0 - R.v_peak), 0, 1); lim[self.rarm[6]] = min(lim[self.rarm[6]], np.interp(math.degrees(jq[self.rarm[5]]), I['wrist']['deg'], I['wrist']['side_peak'])); d.ctrl[self.ba] = np.clip(tau, -lim, lim) - np.where(np.isin(np.arange(R.n), self.rarm), 0, R.friction * np.tanh(jv / R.vs)); d.ctrl[self.ha] = hand; mujoco.mj_step(m, d)
            hv = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, self.w, hv, 0); fast[int(i > 240)] = max(fast[int(i > 240)], float(np.linalg.norm(hv[3:])))
            if keep: path.append(d.qpos.copy())
            if d.qpos[2] < .4 or not np.isfinite(d.qpos[2]): up = False; break
            H = [frame()] + H[:2]
        X = d.body("cup"); e = np.hypot(*(X.xpos[:2] - P[-1, 27:29])); ok = bool(up and done(self.job, X.xpos, X.xmat.reshape(3, 3)[:, 2], np.abs(d.qvel[self.cv:self.cv + 3]).max(), P[-1, 27:33])); return dict(fast=[round(v, 2) for v in fast], plan=int(plan), mu=round(float(mu), 3), mass=round(float(m.body_mass[c]), 3), ok=ok, up=up, err=float(e * 1000), axis=X.xmat.reshape(3, 3)[:, 2].round(3).tolist(), z=float(X.xpos[2]), base=np.abs(np.array(errs)).max(0).round(1).tolist() if errs else None, path=np.array(path, np.float32) if keep else None)


def job(x):
    global W
    if "W" not in globals(): W = Whole(x[0], x[1], x[6])
    return W.run(x[2], x[3], x[4], x[5])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--body", required=True); p.add_argument("--cup"); p.add_argument("--job", choices=list(JOBS), default="cup"); p.add_argument("--trials", type=int, default=32); p.add_argument("--jobs", type=int, default=2); p.add_argument("--rough", type=float, default=1.); p.add_argument("--off", type=float, default=.015); p.add_argument("--seed", type=int, default=5); p.add_argument("--out"); a = p.parse_args(); n = len(np.load(JOBS[a.job]["lib"])["plans"]); pick = np.random.default_rng(a.seed).permutation(n)[:a.trials]
    with mp.get_context("spawn").Pool(a.jobs) as P: R = list(P.imap_unordered(job, [(a.body, a.cup, int(k), i + 1000 * (a.seed - 5), a.rough, a.off, a.job) for i, k in enumerate(pick)]))
    print(f"placed {sum(r['ok'] for r in R)}/{len(R)}, stayed up {sum(r['up'] for r in R)}/{len(R)}, largest torso error x y z mm, lean and yaw deg: median {np.median([r['base'] for r in R if r['base']], 0)}, median place error of the good ones {np.median([r['err'] for r in R if r['ok']] or [0]):.0f} mm")
    if a.out: json.dump(R, open(a.out, "w"), default=str)
