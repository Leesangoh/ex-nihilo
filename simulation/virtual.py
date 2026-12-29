"""The simulated electronics behind the same interface as the real robot (computer/panel.py). Without a body every motor turns on the bench."""
import ctypes as C, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "computer"))
from panel import Base, Panel, NJ, NODE_OF
_L = C.CDLL(os.path.join(H, "world.so")); P = C.c_void_p; D = C.POINTER(C.c_double); I = C.c_int
for n, r, a in (("world_new", P, [C.c_uint]), ("world_panel", P, [P]), ("world_free", None, [P]), ("world_reboot", None, [P]), ("world_saved", I, [P, P, I]), ("world_load", None, [P, P]), ("world_bench", None, [P, I, I, I]), ("world_switch", None, [P, I, I, I, I]), ("world_set", None, [P, I, C.c_double]),
                ("world_imu", None, [P, D, D]), ("world_run", None, [P, C.c_double] + [D] * 6), ("world_truth", None, [P, D, D]), ("world_info", None, [P, D]), ("world_mark", None, [P]), ("panel_size", I, [])): f = getattr(_L, n); f.restype = r; f.argtypes = a
assert _L.panel_size() == C.sizeof(Panel), "panel.h and panel.py differ"
d = lambda a: a.ctypes.data_as(D)


class Virtual(Base):
    H = .0005                                                    # s, step of the body
    def __init__(self, seed=1):
        self.w = _L.world_new(seed); self.attach(Panel.from_address(_L.world_panel(self.w))); self.q, self.dq, self.tau = np.zeros(NJ), np.zeros(NJ), np.zeros(NJ); self.hq, self.hdq, self.htau = np.zeros(32), np.zeros(32), np.zeros(32); self.body = None; self.sw = [0, 0, 1, 1]; self.quat, self.gyro = np.array([1., 0, 0, 0]), np.zeros(3)

    def step(self):
        """one step of the body and 25 steps of the current loops"""
        if self.body: self.body.sense(self)
        _L.world_imu(self.w, d(self.quat), d(self.gyro)); _L.world_run(self.w, self.H, d(self.q), d(self.dq), d(self.hq), d(self.hdq), d(self.tau), d(self.htau))
        if self.body: self.body.move(self)

    def wait(self, dt):
        for _ in range(max(1, round(dt / self.H))): self.step()

    def switch(self, key=None, start=None, stop=None):
        """key switch, start button, stop button (True: pressed)"""
        if key is not None: self.sw[0] = int(key)
        if start is not None: self.sw[1] = int(start)
        if stop is not None: self.sw[2] = self.sw[3] = int(not stop)
        _L.world_switch(self.w, *self.sw)

    def set(self, what, v): _L.world_set(self.w, dict(computer=0, cut_line=1, battery=2).get(what, what), float(v))
    def bench(self, drives, left, right): _L.world_bench(self.w, int(drives), int(left), int(right))
    def saved(self): n = _L.world_saved(self.w, None, 0); b = C.create_string_buffer(n); _L.world_saved(self.w, b, n); return b.raw
    def load(self, raw): _L.world_load(self.w, C.create_string_buffer(raw, len(raw)))
    def mark(self): _L.world_mark(self.w)
    def truth(self): a, b = np.zeros(NJ), np.zeros(32); _L.world_truth(self.w, d(a), d(b)); return a, b
    def info(self):
        o = np.zeros(28); _L.world_info(self.w, d(o)); return dict(t=o[0], bus=o[1], current=o[2], peak=o[3], brake=o[4], energy=o[5], load=o[6:10].copy(), late=o[10:14].copy(), fuse=o[14:26].copy(), box=int(o[26]), fault=int(o[27]))
    def __del__(self):
        if getattr(self, "w", None): _L.world_free(self.w); self.w = None
