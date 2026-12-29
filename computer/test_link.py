#!/usr/bin/env python3
"""Tests link_socketcan without a robot: local sockets in place of the four CAN lines, a fake serial port in place of the motion sensor.   python test_link.py"""
import ctypes as C, math, mmap, os, pty, socket, struct, subprocess, sys, tempfile, threading, time
import numpy as np
from panel import NJ, NODE_OF, OP, Panel, Real
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); exe = os.path.join(T, "l"); subprocess.run(["cc", "-O2", "-o", exe, "link_socketcan.c", "link.c", "-lm"], cwd=H, check=True)
LINE = lambda n: 0 if n < 3 or 14 <= n < 20 else 1 if n == 3 or 20 <= n < 26 else 2 if n < 9 or n in (26, 27) else 3; F = "<IBBBB64s"; ENV = dict(os.environ, EX_NIHILO_PANEL=os.path.join(T, "panel")); bad = 0


class Fake(threading.Thread):
    """all boards of the robot: statuses at 500 Hz, answers to service requests, notes what it is told"""
    def __init__(self):
        super().__init__(daemon=True); self.s = []
        for k in range(4): s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM); s.bind(f"{T}/can{k}"); s.setblocking(False); self.s.append(s)
        self.master, slave = pty.openpty(); self.port = os.ttyname(slave); self.goal = np.full(NJ, np.nan); self.t_goal = []; self.stop = [0] * 4; self.beats = 0; self.silent = set(); self.sit = False; self.go_on = True; self.imu = True; self.junk = False
    def send(self, k, i, d):
        try: self.s[k].sendto(struct.pack(F, i, len(d), 1, 0, 0, d.ljust(64, b"\0")), f"{T}/can{k}.pc")
        except OSError: pass
    def run(self):
        n = 0; t = time.monotonic()
        while self.go_on:
            t += .002; time.sleep(max(0, t - time.monotonic())); n += 1
            for j in range(NJ):
                if j not in self.silent: self.send(LINE(j), 0x200 + j, struct.pack("<hhhHBBBbHBB", int((.01 * j) / 4 * 32767), 0, 0, 4680, 70, 65, 1, 0, 0, 5, 0))
            if n % 2 == 0:
                for h in range(2):
                    for b in range(4): self.send(2 + h, 0x310 + 4 * h + b, struct.pack("<4h4b4B4B4B8x", *[1000 * (b + 1)] * 4, *[0] * 4, *[70] * 4, *[2] * 4, *[0] * 4))
            if n % 10 == 0: self.send(1, 0x020, struct.pack("<BBHHHHhBBBBBBHH10x", 3, 80, 0, 0, 4700, 4690, 100, 60, 60, 60, 60, 100, 1, 3600, 3610))
            if self.imu:
                d = struct.pack(">HB4f", 0x2010, 16, math.cos(.05), 0, math.sin(.05), 0) + struct.pack(">HB3f", 0x8020, 12, .1, .2, .3) + struct.pack(">HBH", 0x1020, 2, n & 65535); m = bytes([0xFF, 0x36, len(d)]) + d; m = b"\xFA" + m + bytes([-sum(m) & 255]); os.write(self.master, (b"\xFA\x00\xFA\xFF" if self.junk and n % 7 == 0 else b"") + m)
            for k in range(4):
                while True:
                    try: f = self.s[k].recv(200)
                    except BlockingIOError: break
                    i, l, fl, _, _, d = struct.unpack(F, f)
                    if 0x100 <= i < 0x104:
                        for s in range(8):
                            q = struct.unpack_from("<h", d, 8 * s)[0]
                            if d[8 * s:8 * s + 8] != b"\xff" * 8: self.goal[8 * (i - 0x100) + s] = q * 4 / 32767
                        if i == 0x100 and k == 0: self.t_goal.append(time.monotonic())
                    elif i == 1: self.stop[k] += 1
                    elif i == 0x30: self.beats += 1
                    elif 0x400 <= i < 0x440: op, arg, c, a = struct.unpack_from("<BBHf", d); self.send(k, i + 0x80, struct.pack("<BBHffI", op, 1, c, a * 2, 0, 7))


def note(what, ok, more=""):
    global bad
    bad += not ok; print(f"{'ok    ' if ok else 'FAILED'} {what}   {more}")


r = Fake(); r.start(); p = subprocess.Popen([exe] + [f"{T}/can{k}" for k in range(4)] + [r.port], env=ENV, stderr=subprocess.DEVNULL); time.sleep(.6); b = Real(ENV["EX_NIHILO_PANEL"]); b.wait(.3)
note("30 drives, both hands, power box and motion sensor are heard", b.p.alive == 31, b.p.alive); note("battery", b.p.box_soc == 80 and abs(b.p.box_v - 47) < .01, b.p.box_v); note("motion sensor: turn and rate", abs(b.quat[2] - math.sin(.05)) < 1e-6 and np.allclose(b.gyro, [.1, .2, .3]), b.quat.round(4))
r.junk = True; b.wait(1); note("rubbish between the messages of the sensor does no harm", b.p.alive == 31); note("drive answers a service request", (lambda a: a is not None and a[0] == 1 and abs(a[1] - 3) < 1e-6)(b.drive(17, "PING", 0, 1.5)))
q = np.linspace(-.3, .3, NJ); b.arr["q"][:] = q; b.arr["kp"][:] = 100; b.p.beat += 1; b.p.run = 1; r.t_goal.clear(); bt = 0
for _ in range(100): b.p.beat += 1; b.wait(.02)
import linkage; i = [k for k in range(NJ) if k not in (2, 9, 10, 16, 17, 22, 23, 28, 29)]; note("targets arrive at the right nodes", np.abs(r.goal[[NODE_OF[k] for k in i]] - q[i]).max() < 2e-4 and not np.isnan(r.goal).any(), f"largest error {np.abs(r.goal[[NODE_OF[k] for k in i]] - q[i]).max():.5f} rad")
g = np.diff(r.t_goal) * 1000; note("500 times a second", abs(len(g) - 1000) < 60, f"{len(g)} in 2 s, longest gap {g.max():.1f} ms"); note("robot still running", not b.p.why, b.p.why); r.stop = [0] * 4
r.silent.add(12); t = time.monotonic()
while not any(r.stop) and time.monotonic() - t < 1: b.p.beat += 1; b.wait(.005)
note("one drive goes silent: stop on every line", True if all(r.stop) or (b.wait(.05) or all(r.stop)) else False, f"{1000 * (time.monotonic() - t):.0f} ms, reason {b.p.why}"); b.p.run = 0; b.p.why = 0; r.silent.clear(); b.wait(.2); r.stop = [0] * 4
b.p.run = 1; b.wait(.3); note("Python program hangs: stop on every line", all(r.stop) and b.p.why & 8, f"reason {b.p.why}"); b.p.run = 0; b.p.why = 0; b.wait(.1); r.stop = [0] * 4
r.imu = False; b.wait(.1); b.p.run = 1; b.p.beat += 1; b.wait(.05); note("motion sensor silent: stop", all(r.stop) and b.p.why & 32, f"reason {b.p.why}"); b.p.run = 0; r.stop = [0] * 4
p.terminate(); time.sleep(.3); note("program ended: it says stop on the way out", all(r.stop), r.stop); r.go_on = False; print("all passed" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
