"""Perfect motors behind the same interface: joint springs without electronics. For quick tests of the programs of the computer alone."""
import ctypes as C, math
import numpy as np
from panel import Base, Panel, NJ, NODE_OF
from whole_robot import FR, VS, RATIO, PALM, META, JOINTS
PK, V0, VP = (np.array([META[n][k] for n in JOINTS], float) for k in ("peak", "v0", "v_peak")); HKP = np.array([3.5, 9, 3.5, 3.5] + [3.5, 7, 3.5] * 4); HMAX = np.array([.95, 3.76, .95, .95] + [.95, 2., .95] * 4)


class Ideal(Base):
    def __init__(self, seed=1, H=.001):
        self.H = H; self.attach(Panel()); self.q, self.dq, self.tau = np.zeros(NJ), np.zeros(NJ), np.zeros(NJ); self.hq, self.hdq, self.htau = np.zeros(32), np.zeros(32), np.zeros(32); self.quat, self._g = np.array([1., 0, 0, 0]), np.zeros(3); self.zero = np.random.default_rng(seed + 9).uniform(-.0026, .0026, NJ); self.t = 0.; self.body = None; self.p.alive = 31; self.gyro_ = np.zeros(3)

    def step(self):
        a = self.arr; self.__dict__["gyro"] = self.gyro_; self.body.sense(self); a["sq"][:] = self.q + self.zero; a["sdq"][:] = self.dq; a["shand_q"][:] = self.hq; a["quat"][:] = self.quat; a["gyro"][:] = self.gyro_
        if self.p.run: t = a["kp"] * (a["q"] - a["sq"]) + a["kd"] * (a["dq"] - self.dq) + a["tau"]; lim = PK * np.clip((V0 - np.sign(t) * self.dq) / (V0 - VP), 0, 1); self.tau[:] = np.clip(t, -lim, lim)
        else: self.tau[:] = 0
        self.htau[16:] = np.clip(HKP * (a["hand_q"][16:] - .02 * self.hdq[16:] - self.hq[16:]), -HMAX, HMAX) if self.p.run else 0; a["shand_i"][16:] = self.htau[16:] / (75.11 * RATIO * np.where(PALM, .0082, .00657)); self.body.move(self); self.t += self.H

    def wait(self, dt):
        for _ in range(round(dt / self.H)): self.step()
    def info(self): return dict(t=self.t)
