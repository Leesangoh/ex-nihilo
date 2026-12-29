"""The shared block of memory of panel.h, seen from Python, and the two ways to reach it: the real robot and the simulated electronics."""
import ctypes as C, math, mmap, os, time
import numpy as np
NJ = 30; U, D, F = C.c_uint32, C.c_double, C.c_float
NODE_OF = [0, 1, 2, 3, 4, 5, 6, 7, 8, 26, 27, 9, 10, 11, 12, 13, 28, 29, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25]
OP = dict(PING=1, CALIBRATE=2, ZERO=3, SAVE=4, READ=5, SWEEP=6, SET=7, HOME=8)
STATE = ("off", "ready", "running", "stopping", "fault", "calibrating"); BOX = ("off", "charging the bus", "self test", "ready", "running", "stopping", "fault", "waiting for 24 V and 18 V")
WHY = {1: "power box or stop button", 2: "a drive is silent", 4: "a drive has a fault", 8: "the controller was too slow", 16: "asked to stop", 32: "the motion sensor is silent"}


class Panel(C.Structure):
    _fields_ = [("beat", U), ("run", U), ("stop", U), ("setup", U)] + [(k, D * NJ) for k in ("q", "dq", "kp", "kd", "tau")] + [("hand_q", D * 32), ("hand_force", D * 2), ("hand_mode", U * 2), ("ask", U), ("ask_id", U), ("ask_op", U), ("ask_arg", U), ("ask_a", F),
        ("ms", U), ("answer", U), ("answer_arg", U), ("answer_a", F), ("answer_b", F), ("answer_c", U), ("alive", U), ("why", U)] + [(k, D * NJ) for k in ("sq", "sdq", "stau", "drive_dq", "drive_q", "drive_bus")] + [(k, U * NJ) for k in ("drive_state", "drive_fault", "drive_share")] + [("t_wind", D * NJ), ("t_case", D * NJ), ("v_bus", D),
        ("shand_q", D * 32), ("shand_i", D * 32), ("shand_t", D * 32), ("shand_state", U * 32), ("shand_fault", U * 32), ("box_state", U), ("box_fault", U), ("box_soc", U), ("box_buttons", U), ("box_v", D), ("box_i", D), ("box_t", D * 4), ("box_cell", D * 2), ("box_power", D), ("quat", D * 4), ("gyro", D * 3)]


class Base:
    """arr: the fields as numpy arrays that point into the shared block"""
    def attach(self, panel):
        self.p = panel; self.arr = {n: np.ctypeslib.as_array(getattr(panel, n)) for n, t in Panel._fields_ if hasattr(t, "_length_")}

    def __getattr__(self, k):
        a = self.__dict__.get("arr", {}).get(k)
        if a is None: raise AttributeError(k)
        return a

    def ask(self, id_, op, arg=0, a=0., wait=.05):
        """one service request to a drive (id 0x400 + node) or a hand controller (0x440 + 4 side + block). Returns arg, a, b, c or None"""
        p = self.p; p.ask_id, p.ask_op, p.ask_arg, p.ask_a = id_, OP[op], arg, a; p.ask += 1
        for _ in range(int(wait / .005)):
            self.wait(.005)
            if p.answer == p.ask: return p.answer_arg, p.answer_a, p.answer_b, p.answer_c
        return None

    def drive(self, node, op, arg=0, a=0.): return self.ask(0x400 + node, op, arg, a)
    def finger(self, side, i, op, a=0.): return self.ask(0x440 + 4 * side + i // 4, op, i % 4, a)


class Real(Base):
    """the robot: link_socketcan runs beside this program and owns the CAN lines"""
    def __init__(self, path="/dev/shm/ex-nihilo"):
        f = os.open(path, os.O_RDWR); self.mem = mmap.mmap(f, C.sizeof(Panel)); os.close(f); self.attach(Panel.from_buffer(self.mem)); self.t = time.monotonic()

    def wait(self, dt):
        self.t = max(self.t + dt, time.monotonic() - dt); s = self.t - time.monotonic()
        if s > 0: time.sleep(s)
