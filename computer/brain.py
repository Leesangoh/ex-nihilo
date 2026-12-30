"""Slow half of the robot computer, 50 times a second: knows where the body is, runs the trained networks, writes joint targets.

Only things that the robot can measure are used: joint angles and speeds from the drives, turn rate and up direction from the motion sensor in the
pelvis, the place of the dish from the camera. Physics model: training/robot/*.xml, used here for lengths and weights only. numpy and mujoco, no torch.
"""
import json, math, os, sys
import mujoco, numpy as np
from set_up import JOINTS
H = os.path.dirname(os.path.abspath(__file__)); ROBOT = os.path.join(H, "..", "training", "robot"); D = math.pi / 180; NJ = 30; PDT = .02
IX = {n: i for i, n in enumerate(JOINTS)}; ACT = np.array([IX[f"{s}_{j}"] for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")] + [IX[j] for j in ("waist_yaw", "waist_roll", "waist_pitch")])
ARM = np.array([[IX[f"{s}_{j}"] for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw", "wrist_pitch", "wrist_side")] for s in ("left", "right")]); SEEN = [i for i, n in enumerate(JOINTS) if "neck" not in n]; SCALE = np.array([.5, .3, .3, .5, .4, .3] * 2 + [.2] * 3)
G = dict(hip_pitch=(300, 10), hip_roll=(300, 10), hip_yaw=(120, 3.5), knee=(350, 12), ankle_pitch=(200, 6), ankle_roll=(80, 2), waist_yaw=(120, 3.5), waist_roll=(300, 9), waist_pitch=(300, 10), neck_yaw=(15, .6), shoulder_pitch=(200, 12), shoulder_roll=(200, 12), shoulder_yaw=(80, 3), elbow=(150, 7), wrist_yaw=(20, .8), wrist_pitch=(20, .8), wrist_side=(20, .8))
KP, KD = (np.array([G[n.replace("left_", "").replace("right_", "")][k] for n in JOINTS], float) for k in (0, 1))
ARM_SPEED = np.array([2.5, 2., 2.5, 3., 3., 3., 3.]) * PDT * .5; H0 = .775; REST_L = np.array([0, .35, .15, -.30, .98, 0, 0]); READY = np.array([-.25, -.22, 0., -1.75, -.5, 0, 0]); PX, PY = -.38, .12; LEAD, RISE = 200, 120
STAND = np.zeros(NJ); 
for s_, g_ in (("left", 1), ("right", -1)): STAND[IX[s_ + "_hip_pitch"]], STAND[IX[s_ + "_knee"]], STAND[IX[s_ + "_ankle_pitch"]], STAND[IX[s_ + "_shoulder_roll"]], STAND[IX[s_ + "_elbow"]] = -.25, .5, -.25, g_ * 15 * D, -.35
HANG = STAND[ARM]


class Net:
    def __init__(self, name): z = np.load(os.path.join(H, "nets", name + ".npz")); self.m, self.s = z["mean"], z["scale"]; self.L = [(z[f"W{i}"], z[f"b{i}"]) for i in range(sum(k[0] == "W" for k in z.files))]; self.period, self.swing, self.gait, self.arm, self.hand = map(float, z["cfg"])
    def __call__(self, o):
        x = np.clip((o - self.m) * self.s, -8, 8)
        for i, (W, b) in enumerate(self.L): x = W @ x + b; x = x if i == len(self.L) - 1 else np.where(x > 0, x, np.expm1(np.minimum(x, 0)))
        return x


def crouch(h, lean):
    """legs and waist for a pelvis height and a lean, feet flat"""
    q = STAND.copy(); c = np.clip((h - .09) / .37, .6, 1.985); s = min(math.acos(c / 2), .62); t = math.acos(np.clip(c - math.cos(s), -1, 1)); w = lean / 2
    for sd in ("left", "right"): q[IX[sd + "_hip_pitch"]], q[IX[sd + "_knee"]], q[IX[sd + "_ankle_pitch"]] = -t - (lean - w), t + s, -s
    q[IX["waist_pitch"]] = w; return q


class Body:
    """where every part of the robot is, from what the sensors say. The feet stand still, so the place of the pelvis follows from the legs"""
    def __init__(self, xml):
        m = self.m = mujoco.MjModel.from_xml_path(os.path.join(ROBOT, xml)); self.d = mujoco.MjData(m); J = [m.joint(n).id for n in JOINTS]; self.q, self.v = m.jnt_qposadr[J], m.jnt_dofadr[J]; self.lo, self.hi = m.jnt_range[J].T; self.feet = [m.body(s + "_ankle_roll").id for s in ("left", "right")]; self.top, self.wrist = m.body("waist_pitch").id, m.body("right_wrist_side").id
        a = [i for i in range(m.nu) if m.actuator(i).name[0] == "m" and m.actuator(i).name[1:].isdigit()]; self.hand = np.array([m.jnt_qposadr[m.actuator_trnid[i, 0]] for i in a], int); self.hr = m.jnt_range[[m.actuator_trnid[i, 0] for i in a]]; self.yaw0 = 0.; self.epoch = 0; self.bias = np.zeros(m.nv)
        self.set(STAND, [1, 0, 0, 0]); self.ankle_z = None; self.foot0 = self.mid(); self.d.qpos[:3] = 0; self.dep = [(int(m.jnt_qposadr[m.eq_obj1id[e]]), int(m.jnt_qposadr[m.eq_obj2id[e]]), m.eq_data[e, :5].copy()) for e in range(m.neq) if m.eq_type[e] == mujoco.mjtEq.mjEQ_JOINT]

    def mid(self): return np.mean([self.d.xpos[f] for f in self.feet], 0)
    def set(self, q, quat, hand=None):
        d = self.d; d.qpos[:3] = 0; d.qpos[3:7] = quat; d.qpos[self.q] = q
        if hand is not None and len(self.hand):
            d.qpos[self.hand] = hand
            for a, b, c in self.dep: x = d.qpos[b] - self.m.qpos0[b]; d.qpos[a] = self.m.qpos0[a] + np.polyval(c[::-1], x)
        mujoco.mj_kinematics(self.m, d)

    def place(self, x, y, yaw, sole=.09):
        """called while the robot stands still: place of the pelvis in the kitchen and the direction it faces, from the marker on the bench. sole: height of the ankles over the floor"""
        self.epoch += 1; self.yaw0 += yaw - self.facing(); self.update(self.bot); m = self.mid() - self.d.xpos[1]; self.foot0 = np.array([x + m[0], y + m[1], sole]); self.update(self.bot)

    def facing(self): R = self.d.xmat[1].reshape(3, 3); return math.atan2(R[1, 0], R[0, 0])
    def update(self, bot):
        self.bot = bot; w, x, y, z = bot.quat; c, s = math.cos(self.yaw0 / 2), math.sin(self.yaw0 / 2); quat = [c * w - s * z, c * x - s * y, c * y + s * x, c * z + s * w]; self.jq, self.jv, self.gyro = bot.sq.copy(), bot.sdq.copy(), bot.gyro.copy(); self.hq = bot.shand_q[16:].copy()
        self.set(self.jq, quat, self.hq); d, m = self.d, self.m; d.qpos[:3] = self.foot0 - self.mid(); d.qvel[:] = 0; d.qvel[3:6] = self.gyro; d.qvel[self.v] = self.jv; mujoco.mj_kinematics(m, d); mujoco.mj_comPos(m, d); mujoco.mj_comVel(m, d); mujoco.mj_rne(m, d, 0, self.bias)
        w, x, y, z = quat; self.down = -np.array([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]); return self


class Guard:
    """keeps the arms off the body and off each other: a step of an arm goal that would bring a forearm or a hand closer than GAP to the body is not taken. Uses the simple shapes of the physics model"""
    GAP = .004
    BUTTON, CLEAR = np.array([-.13, 0., .330]), .12                              # the stop button on the back, in the frame of the chest. A person's hand has to get there, so the robot's own hands stay 12 cm away
    def __init__(self, B):
        m = self.m = B.m; self.d = mujoco.MjData(m); self.B = B; g = lambda n: m.geom(n).id; has = {m.geom(i).name for i in range(m.ngeom)}; F = lambda s: [g(n) for n in ([f"{s}_wrist_yaw_0", f"{s}_wrist_side_0", f"{s}_wrist_side_fingers"] + (["palm"] if s == "right" else [])) if n in has]
        body = [g(n) for n in ("pelvis_0", "waist_pitch_0", "waist_pitch_1", "neck_yaw_0", "left_hip_yaw_0", "right_hip_yaw_0", "left_knee_0", "right_knee_0")]; self.pairs = [[(a, b) for a in F(s) for b in body] for s in ("left", "right")]; self.both = [(a, b) for a in F("left") for b in F("right")]; self.chest = m.body('waist_pitch').id; self.last = None; self.refused = 0; self.near = 9.

    def gap(self, q, pairs): d = self.d; d.qpos[:] = self.B.d.qpos; d.qpos[self.B.q] = q; mujoco.mj_kinematics(self.m, d); return min((mujoco.mj_geomDistance(self.m, d, a, b, .05, None) for a, b in pairs), default=.05)
    def button(self, k):
        """distance of arm k from the ball around the stop button, in the pose of the last gap(). Counted from the ball around each shape, so it is never too large"""
        d = self.d; p = d.xpos[self.chest] + d.xmat[self.chest].reshape(3, 3) @ self.BUTTON; return min((np.linalg.norm(d.geom_xpos[a] - p) - self.m.geom_rbound[a] for a in {a for a, _ in self.pairs[k]}), default=9.) - self.CLEAR
    def __call__(self, q):
        """q: joint goals. Returns them with the last good goal for an arm that would touch"""
        if self.last is None: self.last = q.copy(); return q
        q = q.copy(); old = self.last
        for k in (0, 1):
            pairs = self.pairs[k] + self.both; now = self.gap(q, pairs); self.near = min(self.near, now)
            if now >= self.GAP:
                b = self.button(k)
                if b < 0:
                    keep = q.copy(); keep[ARM[k]] = old[ARM[k]]; self.gap(keep, [])
                    if self.button(k) > b: q = keep; self.refused += 1
                continue
            if now < self.GAP:
                keep = q.copy(); keep[ARM[k]] = old[ARM[k]]
                if self.gap(keep, pairs) > now: q = keep; self.refused += 1
        self.last = q.copy(); return q


class Eyes:
    """where the dish is: place of its middle and its axis, both in the frame of the upper body. See camera.py for the one that looks at pictures"""
    def see(self, brain): raise NotImplementedError
    def pose(self, brain):
        """place x, y of the pelvis in the kitchen and the direction it faces, from the marker on the bench"""
        raise NotImplementedError


class Brain:
    def __init__(self, bot, xml="reach.xml", say=print):
        self.bot, self.B, self.say = bot, Body(xml), say; self.net = Net("balance"); self.cmd = np.array([0, 0, 0, H0, 0.]); self.a = np.zeros(15); self.arms = HANG.copy(); self.hist = None; self.phase = -.35; self.moving = 0.; self.hand = OPEN_LEFT.copy(); self.ey = self.er = 0.; self.log = []; self.guard = Guard(self.B)

    def send(self, q, hand=None, kp=1., hold=True):
        b = self.bot; b.arr["q"][:] = self.guard(np.clip(q, self.B.lo, self.B.hi)); b.arr["dq"][:] = 0; b.arr["kp"][:] = KP * kp; b.arr["kd"][:] = KD; t = np.zeros(NJ); t[ARM.ravel()] = self.B.bias[self.B.v[ARM.ravel()]] if hold else 0; b.arr["tau"][:] = t
        if hand is not None: self.hand = np.asarray(hand, float)
        b.arr["hand_q"][16:] = self.hand; b.arr["hand_q"][:16] = OPEN_LEFT; b.arr["hand_force"][:] = 1.; b.arr["hand_mode"][:] = 1; b.p.beat += 1

    def tick(self):
        self.bot.wait(PDT); self.B.update(self.bot); return self.ok()

    def ok(self): return bool(self.bot.p.run) and not self.bot.p.why

    # ---------------------------------------------------------------- from the rope onto the feet
    def take(self, arms=None, seconds=3.):
        """joints from wherever they hang to the standing pose. The robot hangs on its rope, soles off the floor"""
        if arms is not None: self.arms = np.array(arms, float)
        self.B.update(self.bot); q0 = self.B.jq.copy(); g = crouch(H0, 0); g[ARM.ravel()] = self.arms.ravel(); n = int(seconds / PDT); self.bot.p.why = 0; self.send(q0); self.bot.p.run = 1
        for i in range(n): u = (i + 1) / n; self.send(q0 + (g - q0) * u * u * (3 - 2 * u)); self.tick()
        return self.ok()

    def hold(self, seconds):
        g = crouch(H0, 0); g[ARM.ravel()] = self.arms.ravel()
        for _ in range(int(seconds / PDT)): self.send(g); self.tick()
        return self.ok()

    # ---------------------------------------------------------------- balance
    def frame(self):
        B, c = self.B, self.cmd; jq = B.jq - STAND; jq[IX["waist_yaw"]] -= self.ey; jq[IX["waist_roll"]] -= self.er
        return np.concatenate([B.gyro * .25, B.down, [c[0], c[1], c[2], (c[3] - H0) * 4, c[4], math.sin(self.phase) * self.moving, math.cos(self.phase) * self.moving], jq[SEEN], B.jv[SEEN] * .05, (self.arms - HANG).ravel(), self.a])

    def balance(self, want, arms, hand=None, face=False):
        """one step of 20 ms. want: speed x y, turn, pelvis height, lean. arms: goals of both arms"""
        f = self.frame(); self.hist = [f] * 3 if self.hist is None else [f] + self.hist[:2]; self.a = np.clip(self.net(np.concatenate(self.hist)), -6, 6); n = self.net; self.phase = (self.phase + 2 * math.pi * PDT / n.period) % (2 * math.pi); c = self.cmd; ref = crouch(c[3], c[4]); g = np.array(arms, float)
        if not self.busy: sw = .22 * math.sin(self.phase) * self.moving * np.clip(c[0] / .7, -1, 1); g[0, 0] += sw; g[1, 0] -= sw; self.arms = self.arms + np.clip(g - self.arms, -ARM_SPEED * 2, ARM_SPEED * 2)
        else: self.arms = np.array([self.arms[0] + np.clip(g[0] - self.arms[0], -ARM_SPEED, ARM_SPEED), g[1]])
        s0 = math.sin(math.pi * (.5 - n.swing))
        for sd, s in (("left", 1), ("right", -1)):
            q = max(0, (s * math.sin(self.phase) * self.moving - s0) / (1 - s0)) * n.gait
            for j, k in (("hip_pitch", -1), ("knee", 2), ("ankle_pitch", -1)): ref[IX[f"{sd}_{j}"]] += k * q
        ref[ACT] += self.a * SCALE
        if face:                                                                # turn waist and chest square to the bench
            R = self.B.d.xmat[self.B.top].reshape(3, 3); self.ey = np.clip(self.ey - .025 * math.atan2(R[1, 0], R[0, 0]), -.35, .35); self.er = np.clip(self.er - .0125 * math.asin(np.clip(R[2, 1], -1, 1)), -.1, .1); ref[IX["waist_yaw"]] += self.ey; ref[IX["waist_roll"]] += self.er
        ref[ARM.ravel()] = self.arms.ravel(); self.send(ref, hand); self.tick()
        want = np.asarray(want, float); lim = np.array([9, 9, 9, .25 * PDT, .8 * PDT]) if not self.busy else np.array([9, 9, 9, .0055, .018]); self.cmd = c + np.clip(want - c, -lim, lim); self.moving = float(np.abs(self.cmd[:3]).sum() > 0); return self.ok()
    busy = False

    def go(self, seconds, vx=0., vy=0., turn=0., height=H0, lean=0., arms=None):
        for _ in range(int(seconds / PDT)):
            if not self.balance((vx, vy, turn, height, lean), HANG if arms is None else arms): return False
        return True

    def approach(self, eyes, x, y, yaw=0., arms=None, seconds=60.):
        """walks to a place in front of the bench by looking at its marker. First to a point 9 cm short of it, because the raised hand must not touch the dish, then on the spot with small steps that
        are steered until the mean over one stride is right. Stops, looks again. If stopping moved it, it aims beside the place by that much and tries again"""
        g = HANG if arms is None else arms; f = np.asarray(eyes.pose(self), float); t = tries = 0; aim = np.array([-.09, 0., 0.]); S = np.zeros(3); stride = max(1, round(self.net.period / PDT)); w = lambda a: math.atan2(math.sin(a), math.cos(a))
        def off(f, more): c, s = math.cos(yaw), math.sin(yaw); gx, gy = x + c * more[0] - s * more[1] - f[0], y + s * more[0] + c * more[1] - f[1]; c, s = math.cos(f[2]), math.sin(f[2]); return np.array([c * gx + s * gy, -s * gx + c * gy, w(yaw + more[2] - f[2])])
        def step(v):
            nonlocal f, t
            t += 1; m = np.asarray(eyes.pose(self), float); d = m - f; d[2] = w(d[2]); f = f + .3 * d; return self.balance((*v, H0, 0), g)
        near = False; E = []
        while t < seconds / PDT:
            e = off(f, aim)
            if not near:                                                              # still far
                if not step(np.clip([1.5 * e[0], 1.5 * e[1], 1.5 * e[2]], [-.25, -.2, -.5], [.35, .2, .5]) * max(1, .14 / max(abs(e[0]) * 1.5, abs(e[1]) * 1.5, .6 * abs(e[2]), 1e-6))): return False
                if math.hypot(e[0], e[1]) < .05 and abs(e[2]) < .15: near = True; aim[:] = [-.035, -.014, -.015]; S[:] = 0; E = []
                continue
            S = np.clip(S + .8 * PDT * e, -.12, .12); E = (E + [e])[-stride:]; m = np.mean(E, 0)
            if not step(np.clip(1.5 * e + S, [-.12, -.12, -.3], [.12, .12, .3])): return False
            if len(E) == stride and math.hypot(m[0], m[1]) < .010 and abs(m[2]) < .03:
                for _ in range(60):
                    if not step((0, 0, 0)): return False
                m = np.mean([eyes.pose(self) for _ in range(20) if step((0, 0, 0))], 0); f = m; e = off(m, np.zeros(3)); r = math.hypot(e[0], e[1]);
                if r < .014 + .002 * tries and abs(e[2]) < .035 + .005 * tries: self.B.place(*m); self.say(f"in front of the bench after {t * PDT:.0f} s, {1000 * r:.0f} mm and {abs(e[2]) / D:.1f} degrees off"); return True
                tries += 1; aim = np.clip(aim + .5 * e, -.04, .04) if tries > 1 else np.array([-.010, -.004, -.008]); E = []
        self.say("could not find a calm stand in front of the bench"); return False

    # ---------------------------------------------------------------- dishes
    def dish(self, job, eyes, plan=None, tail=60):
        """cup: from the counter to the upper rack, turned over. plate: from the draining stand to the lower rack"""
        B = self.B; Z = np.load(os.path.join(ROBOT, job + "_plans.npz")); net = Net(job); let = (332, 345) if job == "plate" else None; self.busy = True
        if plan is None: pos, ax = eyes.see(self); at = B.d.xpos[B.top] + B.d.xmat[B.top].reshape(3, 3) @ pos; e = np.linalg.norm(Z["plans"][:, 0, 27:30] - at, axis=1); plan = int(e.argmin()); self.say(f"dish seen at {np.round(at * 1000)} mm, plan {plan}, {e[plan] * 1000:.0f} mm away")
        P, rise = Z["plans"][plan].astype(float), Z["rise"][plan].astype(float); n = len(P) - 11; self.goal = P[-1, 27:30].copy(); F = np.array([-1., 1., -1.]); eh = el = 0.; ca = np.zeros(23); c0 = None; aim = READY.copy(); hand = P[0, 11:27].copy(); d = B.d; lo, hi = B.lo[ARM[1]], B.hi[ARM[1]]; left = np.array([REST_L, READY]); self.hist = None
        for t in range(LEAD + n + tail):
            i = min(max(t - LEAD, 0), n - 1); p, p1, p5, p8 = (P[min(i + k, len(P) - 1)] for k in (0, 1, 5, 8)); X = d.xpos[B.top]; T = d.xmat[B.top].reshape(3, 3); tl = math.asin(np.clip(T[0, 2], -1, 1))
            eh = np.clip(eh + .03 * (p[2] - X[2]), -.04, .04); el = np.clip(el + .03 * (p[3] - tl), -.15, .15); want = (0, 0, 0, np.clip(p5[2] - .162 * math.cos(p5[3] / 2) + eh, .55, .785), np.clip(p5[3] + el, -.1, .9))
            if t < LEAD - 40: aim = np.clip(rise[min(max(t - 30, 0), RISE)], lo + .02, hi - .02)
            else:
                pos, ax = eyes.see(self); cup, ax = X + T @ pos, T @ ax; h = d.xpos[B.wrist]; Q = d.xmat[B.wrist].reshape(3, 3) * F; L = lambda v: Q.T @ v; aq, av = B.jq[ARM[1]], B.jv[ARM[1]]; ph = i / n * 2 * math.pi
                o = np.concatenate([aq, av * .2, B.hq, (p[4:11] - aq) * 4, p[11:27], (p8[4:11] - p[4:11]) * 4, [(X[2] - p[2]) * 10, (tl - p[3]) * 10], L(cup - h) * 8, L(ax), L(p[27:30] - h) * 8, L(p[30:33]), L(p8[27:30] - h) * 8, L(p8[30:33]), [math.sin(ph), math.cos(ph)], ca]); ca = np.clip(net(o), -5, 5)
                if let and i >= let[0]: c0 = ca.copy() if c0 is None else c0; fade = np.clip(1 - (i - let[1]) / 50, 0, 1); ca = np.concatenate([c0[:7] * fade, ca[7:] if i < let[1] else c0[7:] * fade])
                aim = np.clip(p1[4:11] + ca[:7] * net.arm, lo, hi); hand = np.clip(p1[11:27] + ca[7:] * net.hand, B.hr[:, 0], B.hr[:, 1])
            x = max(abs(aim[5]) + 1.2 * abs(aim[6]), 1e-6); aim[5:7] *= min(1., 62 * D / x); left[1] = aim
            if not self.balance(want, left, hand, face=True): self.busy = False; return False
        self.busy = False; return True


OPEN_LEFT = np.array([1.2, .5, .1, .1] + [0, .1, .15] * 4)
