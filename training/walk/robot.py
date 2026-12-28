"""Robot constants shared by training, evaluation and the standing checks."""
import json, os
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "robot")
XML = os.path.join(ROOT, "walk.xml")
META = os.path.join(ROOT, "walk_meta.json")

# Joint springs and dampers of the motor drive (200 Hz loop here), Nm/rad and Nm s/rad. Our choice, not from the CAD.
GAINS = {"hip_pitch": (300, 10), "hip_roll": (300, 10), "hip_yaw": (120, 3.5), "knee": (350, 12), "ankle_pitch": (200, 6),
         "ankle_roll": (80, 2), "waist_yaw": (120, 3.5), "waist_roll": (300, 9), "waist_pitch": (300, 10), "neck": (15, .6),
         "shoulder_pitch": (100, 4), "shoulder_roll": (100, 4), "shoulder_yaw": (50, 1.8), "elbow": (80, 3), "wrist": (12, .5)}
BEND = 0.25                          # hip pitch -BEND, knee 2 BEND, ankle -BEND: soft knees, flat feet
ARM_OUT = np.deg2rad(15)             # arms held out so that the hands stay clear of the thighs


class Robot:
    def __init__(self, meta=META):
        self.info = json.load(open(meta)); J = self.info["joints"]
        self.names = [j["name"] for j in J]; self.n = len(J); self.ix = {n: i for i, n in enumerate(self.names)}
        for k in ("peak", "ten_s", "cont", "v0", "v_peak", "armature", "friction", "lo", "hi"):
            setattr(self, k, np.array([j[k] for j in J], float))
        g = [next(v for k, v in GAINS.items() if k in n) for n in self.names]
        self.kp = np.array([a for a, _ in g], float); self.kd = np.array([b for _, b in g], float)
        self.vs = np.where(self.armature < .05, .2, .1)      # friction turns over smoothly within this speed, rad/s
        q = np.zeros(self.n)
        for s, sg in (("left", 1), ("right", -1)):
            q[self.ix[s + "_hip_pitch"]] = -BEND; q[self.ix[s + "_knee"]] = 2 * BEND; q[self.ix[s + "_ankle_pitch"]] = -BEND
            q[self.ix[s + "_shoulder_roll"]] = sg * ARM_OUT; q[self.ix[s + "_elbow"]] = -.35
        self.q0 = q
        act = [f"{s}_{j}" for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")]
        act += ["waist_yaw", "waist_roll", "waist_pitch", "left_shoulder_pitch", "right_shoulder_pitch"]
        self.act_names = act; self.act = np.array([self.ix[a] for a in act]); self.na = len(act)
        sc = {"hip_pitch": .5, "knee": .5, "ankle_pitch": .5, "hip_roll": .3, "hip_yaw": .3, "ankle_roll": .3, "waist": .2, "shoulder_pitch": .4}
        self.act_scale = np.array([next(v for k, v in sc.items() if k in a) for a in act])
        # left-right mirror: joint order and signs (pitch joints keep their sign, roll and yaw flip)
        sw = lambda n: n.replace("left_", "@").replace("right_", "left_").replace("@", "right_")
        self.mir = np.array([self.ix[sw(n)] for n in self.names])
        self.mir_sign = np.array([1. if ("pitch" in n or "knee" in n or "elbow" in n) else -1. for n in self.names])
        self.act_mir = np.array([act.index(sw(a)) for a in act]); self.act_mir_sign = self.mir_sign[self.act]

    def torque_limit(self, tau, v):
        """Peak torque up to v_peak, then a straight line to zero at the no-load speed. Braking is not reduced."""
        along = np.sign(tau) * v
        return self.peak * np.clip((self.v0 - along) / (self.v0 - self.v_peak), 0, 1)
