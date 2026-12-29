#!/usr/bin/env python3
"""The whole robot with nothing left out: the programs that would run in its boards, simulated electronics, a body in MuJoCo, the computer's own programs.

    python first_set_up.py                      # once: sets up all 62 motors of a new robot, writes setup.bin
    python whole_robot.py stand walk cup plate stop crash cable        # any of these

The robot starts hanging on a rope with its power off. Key, start button, stand up, rope slack, then the job.
"""
import argparse, math, os, sys, time
os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco, numpy as np
from virtual import Virtual, H, NJ
from brain import ARM, Brain, Eyes, HANG, H0, IX, JOINTS, PX, PY, READY, REST_L, ROBOT, STAND
from set_up import FINGERS
import json
META = {j["name"]: j for j in json.load(open(os.path.join(ROBOT, "walk_meta.json")))["joints"]}; FR = np.array([META[n]["friction"] for n in JOINTS]); VS = np.where(np.array([META[n]["armature"] for n in JOINTS]) < .05, .2, .1)
RATIO = np.array([1, 1.879] + [1] * 14); PALM = np.array([1, 1, 0, 0] + [0, 1, 0] * 4); HF = .018 * np.where(PALM, 1.7, 1) * RATIO


class Room:
    """the physical world: body, bench, dish, the rope of the ceiling hoist"""
    def __init__(self, xml, bot, seed=0, at=(0., 0.), dish=None, hang=.06):
        m = self.m = mujoco.MjModel.from_xml_path(os.path.join(ROBOT, xml)); m.opt.timestep = bot.H; self.r = r = np.random.default_rng(seed); self.d = d = mujoco.MjData(m); J = [m.joint(n).id for n in JOINTS]; self.q, self.v = m.jnt_qposadr[J], m.jnt_dofadr[J]; self.has_hand = m.nu > 40
        if self.has_hand:
            a = [m.actuator(f"m{i}").id for i in range(16)]; j = m.actuator_trnid[a, 0]; self.hq, self.hv = m.jnt_qposadr[j], m.jnt_dofadr[j]; m.actuator_gainprm[a] = 0; m.actuator_biasprm[a] = 0; m.dof_armature[self.hv] = np.where(PALM, 3.07e-4, 8.03e-5) * RATIO ** 2 + 2e-5;                 # the rotor behind its 75:1 gear, as seen from the joint
            d.qpos[self.hq] = np.clip(.3, *(m.jnt_range[j].T + np.array([[.02], [-.02]]))); self.cup = m.body("cup").id; self.cq = int(m.jnt_qposadr[m.joint("cup").id])
        self.top = m.body("waist_pitch").id; d.qpos[:7] = [*at, .785 + hang, 1, 0, 0, 0]; d.qpos[self.q] = 0; d.qpos[self.q[IX["left_shoulder_roll"]]], d.qpos[self.q[IX["right_shoulder_roll"]]] = .12, -.12
        for s in ("left", "right"): d.qpos[self.q[IX[s + "_knee"]]] = .02
        if dish is not None: d.qpos[self.cq:self.cq + 7] = dish
        mujoco.mj_forward(m, d); self.hook = np.array([0, 0, .33]); self.rope = float((d.xpos[self.top] + d.xmat[self.top].reshape(3, 3) @ self.hook)[2]) + .02; self.xy = np.array(at, float); self.k = 0; self.tilt = r.uniform(-1, 1, 2) * math.radians(.3); self.n = 0; self.pull = 0.; self.path = []; self.keep = 0; self.max_force = 0.

    def sense(self, b):
        d = self.d; b.q[:], b.dq[:] = d.qpos[self.q], d.qvel[self.v]
        if self.has_hand: b.hq[16:], b.hdq[16:] = d.qpos[self.hq], d.qvel[self.hv]
        if self.k % 5 == 0:                                                       # motion sensor, 400 Hz: 0.3 degrees of tilt error, a little noise
            e = np.zeros(4); t = np.array([*self.tilt, 0]) + self.r.normal(0, .001, 3); mujoco.mju_axisAngle2Quat(e, t / np.linalg.norm(t), np.linalg.norm(t)); mujoco.mju_mulQuat(b.quat, d.qpos[3:7], e); b.gyro[:] = d.qvel[3:6] + self.r.normal(0, .01, 3) + .003

    def move(self, b):
        d, m = self.d, self.m; d.qfrc_applied[:] = 0; v = d.qvel[self.v]; d.qfrc_applied[self.v] = b.tau - FR * np.tanh(v / VS)
        if self.has_hand: d.qfrc_applied[self.hv] = b.htau[16:] - HF * np.tanh(d.qvel[self.hv] / .1)
        p = d.xpos[self.top] + d.xmat[self.top].reshape(3, 3) @ self.hook; s = p[2] - self.rope
        # somebody steadies the robot while it hangs
        if s < 0: vel = np.zeros(6); mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, self.top, vel, 0); self.pull = min(max(-s * 12000 - 900 * vel[5], 0), 4000); f = np.array([(self.xy[0] - p[0]) * self.pull / 1.5, (self.xy[1] - p[1]) * self.pull / 1.5, self.pull]); f[:2] -= 150 * vel[3:5]; q = np.zeros(m.nv); mujoco.mj_applyFT(m, d, f, np.zeros(3), p, self.top, q); d.qfrc_applied += q
        else: self.pull = 0.
        self.max_force = max(self.max_force, self.pull); mujoco.mj_step(m, d); self.k += 1
        if self.keep and self.k % self.keep == 0: self.path.append(d.qpos.astype(np.float32).copy())


class Told(Eyes):
    """dish position with the error that the networks were trained for. camera.py looks at real pictures instead"""
    def __init__(self, room, seed=0): self.R, self.r = room, np.random.default_rng(seed + 77); self.off = self.r.uniform(-.004, .004, 3); self.poff = self.r.uniform(-1, 1, 3) * [.003, .003, math.radians(.3)]
    def see(self, brain):
        d, t = self.R.d, self.R.top; Q = d.xmat[t].reshape(3, 3); return Q.T @ (d.xpos[self.R.cup] - d.xpos[t]) + self.off + self.r.uniform(-.003, .003, 3), Q.T @ d.xmat[self.R.cup].reshape(3, 3)[:, 2] + self.r.uniform(-.03, .03, 3)

    def pose(self, brain): d = self.R.d; R = d.xmat[1].reshape(3, 3); return np.array([d.xpos[1][0], d.xpos[1][1], math.atan2(R[1, 0], R[0, 0])]) + self.poff + self.r.normal(0, 1, 3) * [.002, .002, math.radians(.2)]


class Test:
    def __init__(self, xml="reach.xml", seed=1, at=(0., 0.), dish=None, setup=None, arms=None, keep=0, say=print):
        self.say = say; self.bot = b = Virtual(seed); b.load(open(setup or os.path.join(H, "setup.bin"), "rb").read()); self.room = Room(xml, b, seed, at, dish); self.room.keep = keep; b.body = self.room; b.bench(False, True, not self.room.has_hand); self.brain = Brain(b, xml, say); self.arms = arms; self.res = []

    def note(self, what, ok, more=""): self.res.append((what, bool(ok), more)); self.say(f"  {'ok    ' if ok else 'FAILED'} {what}{'   ' + more if more else ''}"); return ok

    def start(self):
        b, r = self.bot, self.room; b.wait(.5); b.switch(key=True); b.wait(3.); i = b.info(); ok = self.note("key on: bus charged, self test passed, supplies up", i["box"] == 3, f"bus {i['bus']:.1f} V, highest current {i['peak']:.1f} A"); b.mark()
        self.note("computer hears all 30 drives, both hands, power box, motion sensor", b.p.alive == 31, f"code {b.p.alive}"); b.switch(start=True); b.wait(.3); b.switch(start=False); b.wait(.2); i = b.info(); self.note("start button: gate supply on, every drive ready", i["box"] == 4 and all(s == 1 for s in b.drive_state), f"fault {i['fault']}")
        t = np.abs(b.sq - b.q); self.note("joint angles after the start agree with the body", t.max() < .01, f"largest difference {math.degrees(t.max()):.2f} deg at {JOINTS[int(t.argmax())]}")
        if not self.note("takes the standing pose on the rope", self.brain.take(self.arms), self.why()): return False
        while r.rope > r.d.xpos[r.top][2] + .33 - .001 or r.pull > 550: r.rope -= .05 * .02; self.brain.hold(.02)
        self.brain.hist = None; a = np.array(self.arms) if self.arms is not None else HANG
        for k in range(100): r.rope -= .10 / 100; self.brain.balance((0, 0, 0, H0, 0), a)
        self.brain.busy = False; self.note("rope slack: stands on its own feet", self.brain.ok() and r.pull == 0 and r.d.qpos[2] > .7, self.why() or f"pelvis at {r.d.qpos[2]:.3f} m"); b.mark(); return self.brain.ok()

    def why(self):
        from panel import WHY; w = self.bot.p.why; f = [(JOINTS[i], hex(int(x))) for i, x in enumerate(self.bot.drive_fault) if x]; return ", ".join(v for k, v in WHY.items() if w & k) + (f" {f}" if f else "")

    def power(self, t0):
        i = self.bot.info(); T = i["t"] - t0; F = np.sqrt(i["fuse"] / T); L = [30, 30, 30, 15, 30, 15, 30, 15, 30, 15, 30, 15]; self.note("fuses: rms current below what they carry for ever", (F < L).all(), "highest " + ", ".join(f"{a:.0f} of {l} A" for a, l in sorted(zip(F, L), key=lambda x: -x[0] / x[1])[:3])); self.note("CAN lines have room", (i["load"] / T < .75).all() and i["late"].max() < 3, "busy " + " ".join(f"{100 * x / T:.0f} %" for x in i["load"]) + f", lost frames {i['late'].astype(int).tolist()}")
        self.say(f"         mean power {i['energy'] / T:.0f} W, highest battery current {i['peak']:.0f} A, into the brake resistor {i['brake']:.0f} J")

    def end(self, name="stop button pressed", act=None):
        """the robot must sit down by itself and the power must go away"""
        b, r = self.bot, self.room; r.rope -= 1.; up = r.d.qpos[2]; v = 0.                    # nobody holds the rope
        (act or (lambda: b.switch(stop=True)))()
        for _ in range(1600): b.step(); vel = np.zeros(6); mujoco.mj_objectVelocity(r.m, r.d, mujoco.mjtObj.mjOBJ_BODY, r.top, vel, 0); v = max(v, -vel[5])
        self.brain.bot.p.run = 0
        for _ in range(3200): b.step(); vel = np.zeros(6); mujoco.mj_objectVelocity(r.m, r.d, mujoco.mjtObj.mjOBJ_BODY, r.top, vel, 0); v = max(v, -vel[5])
        off = not b.tau.any(); self.note(f"{name}: sits down, then no motor has current", off and b.info()["box"] != 4, f"pelvis {up:.2f} -> {r.d.qpos[2]:.2f} m without the rope, fastest fall of the chest {v:.2f} m/s"); b.p.why = 0


def bench_test(job, seed=1, keep=0, eyes=None, plan=None, say=print):
    from importlib import import_module; sys.path.insert(0, os.path.join(H, "..", "training")); Z = np.load(os.path.join(ROBOT, job + "_plans.npz")); r = np.random.default_rng(seed + 500); plan = int(r.integers(len(Z["plans"]))) if plan is None else plan; P = Z["plans"][plan].astype(float); a = P[0, 30:33] / np.linalg.norm(P[0, 30:33]); w = 1 + a[2]; q = np.array([w, -a[1], a[0], 0]); q /= np.linalg.norm(q); s = r.uniform(-3, 3); c, s = math.cos(s / 2), math.sin(s / 2); q = np.array([q[0] * c - q[3] * s, q[1] * c + q[2] * s, q[2] * c - q[1] * s, q[3] * c + q[0] * s]); off = r.uniform(-.015, .015, 2) if job == "cup" else r.uniform(-.008, .008, 2)
    t = Test("whole.xml" if job == "cup" else "whole_plate.xml", seed, (PX - .45 + r.uniform(-.05, .05), PY + r.uniform(-.05, .05)), [P[0, 27] + off[0], P[0, 28] + off[1], P[0, 29] + .001, *q], arms=np.array([REST_L, READY]), keep=keep, say=say)
    if job == "plate": m, d = t.room.m, t.room.d; d.mocap_pos[m.body("stand").mocapid[0]] = [d.qpos[t.room.cq], d.qpos[t.room.cq + 1] - .0311, .9]
    if not t.start(): return t
    t.room.rope -= .35                                                                                             # enough slack to squat; the rope still catches before the head can reach the floor
    t0 = t.bot.info()["t"]; E = eyes(t.room, seed) if eyes else Told(t.room, seed)
    if not t.note("walks up to the bench", t.brain.approach(E, PX, PY, 0., t.arms), t.why() or f"pelvis at {1000 * t.room.d.qpos[0]:.0f}, {1000 * t.room.d.qpos[1]:.0f} mm, wanted {1000 * PX:.0f}, {1000 * PY:.0f}"): return t
    ok = t.brain.dish(job, E); X = t.room.d; x, ax = X.xpos[t.room.cup], X.xmat[t.room.cup].reshape(3, 3)[:, 2]; e = x - t.brain.goal
    good = np.hypot(*e[:2]) < .04 and ax[2] < -.98 and abs(e[2]) < .012 if job == "cup" else abs(ax[1]) > .88 and abs(e[0]) < .03 and abs(e[1]) < .021 and abs(x[2] - .30) < .02
    t.note(f"{job} put away", ok and good, t.why() or f"{1000 * np.hypot(*e[:2]):.0f} mm from its place, axis {np.round(ax, 2).tolist()}"); t.power(t0); return t


def run(name, seed, keep=0, eyes=None):
    print(name); T0 = time.time()
    if name in ("cup", "plate"): t = bench_test(name, seed, keep, eyes)
    else:
        t = Test(seed=seed, keep=keep)
        if t.start():
            t0 = t.bot.info()["t"]; d = t.room.d
            if name == "stand": t.note("stands for 5 s", t.brain.go(5) and d.qpos[2] > .7, t.why()); t.power(t0); t.end()
            if name == "walk": x = d.qpos[:2].copy(); ok = t.brain.go(6, vx=.6) and t.brain.go(2); g = d.qpos[:2] - x; t.note("walks 6 s at 0.6 m/s and stops", ok and g[0] > 2.6, t.why() or f"went {g[0]:.2f} m, {g[1]:+.2f} m to the side"); ok = t.brain.go(3, turn=.6) and t.brain.go(1); t.note("turns on the spot", ok, t.why()); t.power(t0); t.end()
            if name == "stop": t.brain.go(2, vx=.6); t.end("stop button pressed while walking")
            if name == "crash": t.brain.go(1); t.end("computer stops working", lambda: t.bot.set("computer", 0))
            if name == "cable": t.brain.go(1); t.end("data cable of the left leg breaks", lambda: t.bot.set("cut_line", 0))
    print(f"  ({time.time() - T0:.0f} s of computing)"); return t


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("jobs", nargs="+"); p.add_argument("--seed", type=int, default=1); p.add_argument("--paths"); p.add_argument("--camera", action="store_true", help="find the dish in rendered pictures"); a = p.parse_args(); bad = 0; E = None
    if a.camera: from see import Camera as E
    for j in a.jobs:
        t = run(j, a.seed, 40 if a.paths else 0, E); bad += sum(not o for _, o, _ in t.res)
        if a.paths: np.savez_compressed(f"{a.paths}_{j}.npz", qpos=np.array(t.room.path), dt=40 * t.bot.H)
    print("everything passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
