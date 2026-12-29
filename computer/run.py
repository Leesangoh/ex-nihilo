#!/usr/bin/env python3
"""Runs the real robot. link_socketcan (start.sh) has to run already, all motors have to be set up (set_up.py list).

    python run.py stand            hangs, stands, stays until Enter, sits down
    python run.py walk 3           walks 3 m forward at 0.5 m/s, then turns
    python run.py cup              walks to the bench and puts the cup into the upper rack
    python run.py plate            the same with the plate and the lower rack

The robot hangs on the ceiling hoist, soles 6 cm off the floor. One person holds the stop button, one works the hoist, nobody else is within 3 m.
These are the same steps that simulation/whole_robot.py takes with the simulated robot.
"""
import math, sys, time
import numpy as np
from panel import BOX, Real, STATE, WHY
from brain import ARM, Brain, D, HANG, H0, JOINTS, PDT, PX, PY, READY, REST_L
from set_up import FINGERS


def why(b):
    f = [f"{JOINTS[i]}: fault {int(x):#x}" for i, x in enumerate(b.drive_fault) if x] + [f"{('left', 'right')[i // 16]} hand, {FINGERS[i % 16]}: fault {int(x):#x}" for i, x in enumerate(b.shand_fault) if x]
    return ", ".join([v for k, v in WHY.items() if b.p.why & k] + f + ([f"power box: fault {b.p.box_fault:#x}"] if b.p.box_fault else [])) or "no reason given"


class Watch:
    """looked at 5 times a second by a person's eyes, and by these limits"""
    def __init__(self, bot): self.b, self.t = bot, 0.
    def __call__(self):
        b = self.b; h, w = int(np.argmax(b.t_wind)), int(np.argmax(b.shand_t)); line = f"battery {b.p.box_soc:3d} % {b.p.box_v:.1f} V {b.p.box_i:5.1f} A   cells {max(b.box_t[:2]):.0f} C   hottest motor {JOINTS[h]} {b.t_wind[h]:.0f} C   finger {FINGERS[w % 16]} {b.shand_t[w]:.0f} C   fuse use {max(b.drive_share)} %"
        bad = "battery below 15 %" if b.p.box_soc < 15 else "a cell is hot" if max(b.box_t[:2]) > 55 else f"{JOINTS[h]} is hot" if b.t_wind[h] > 115 else None
        if time.monotonic() - self.t > .2: self.t = time.monotonic(); print("\r" + line, end="  ", flush=True)
        return bad


def check(b, ok, what, more=""):
    print(("ok      " if ok else "STOP    ") + what + (f": {more}" if more and not ok else ""))
    if not ok: b.p.run = 0; sys.exit(1)


def main(job, a):
    b = Real(); dish = job in ("cup", "plate"); b.p.run = b.p.stop = b.p.setup = 0; b.p.why = 0; xml = {"cup": "whole.xml", "plate": "whole_plate.xml"}.get(job, "reach.xml"); br = Brain(b, xml); arms = np.array([REST_L, READY]) if dish else HANG; eyes = None
    if dish: import camera; eyes = camera.Camera(camera.real(), job, threaded=True); print("cameras see:", ", ".join(eyes.look()) or "no marker yet")
    input("Turn the key. Wait until the lamp stops blinking (3 s). Enter."); b.wait(.5)
    check(b, b.p.box_state == 3, "power box ready", BOX[b.p.box_state]); check(b, b.p.alive == 31, "everything answers", ", ".join(n for k, n in enumerate(("a joint drive is silent (set_up.py list)", "left hand silent", "right hand silent", "power box silent", "motion sensor silent")) if not b.p.alive >> k & 1))
    check(b, b.p.box_soc > 30, "battery", f"{b.p.box_soc} %, charge it first"); check(b, abs(b.quat @ b.quat - 1) < .02 and 1 - 2 * (b.quat[1] ** 2 + b.quat[2] ** 2) > .97, "motion sensor says upright", "it leans more than 14 degrees: the robot hangs crooked, or the sensor sits the wrong way round")
    input("Everybody away from the arms and legs. Press the green start button on the back. Enter."); b.wait(.3); check(b, b.p.box_state == 4 and (b.drive_state == 1).all(), "drives ready", why(b) + " " + ", ".join(JOINTS[i] + " " + STATE[int(s)] for i, s in enumerate(b.drive_state) if s != 1))
    out = [JOINTS[i] for i in range(30) if not br.B.lo[i] - .05 < b.sq[i] < br.B.hi[i] + .05]; check(b, not out, "all joints inside their range", ", ".join(out) + ": zero is wrong"); W = Watch(b)
    input("The arms and legs will now move for 3 seconds. Enter."); check(b, br.take(arms), "standing pose", why(b))

    def wait_for(text):
        """balances in place until Enter, without ever pausing the targets"""
        import select; print("\n" + text + " Enter.")
        while not select.select([sys.stdin], [], [], 0)[0]:
            bad = W()
            if eyes: eyes.tick(br)                                                 # the cameras warm up while it stands
            go = br.hold(PDT) if br.hist is None else br.balance((0, 0, 0, H0, 0), arms)
            if not go: check(b, False, "robot", why(b))
            if bad: print("\n" + bad); break
        sys.stdin.readline()
    wait_for("Lower the hoist until the soles carry the weight and the rope is just tight."); br.hist = None; br.balance((0, 0, 0, H0, 0), arms); wait_for("It balances now. Lower the rope by 10 cm, for bench work by 35 cm, and keep it above the head.")
    br.busy = False; ok = True
    try:
        if job == "walk":
            d = float(a[0]) if a else 2.; ok = br.go(d / .5, vx=.5) and br.go(2) and br.go(3, turn=.5) and br.go(1)
        if dish:
            try: ok = br.approach(eyes, PX, PY, 0., arms) and br.dish(job, eyes)
            except RuntimeError as e: print(f"\n{e}"); ok = False
        check(b, ok, job, why(b)); br.hist = None if br.hist is None else br.hist
        if not dish: wait_for("Done. Take up the rope.")
        else: print("Done. Take up the rope, then press the stop button: it sits down into the rope.")
        while dish and br.ok(): br.balance((0, 0, 0, br.cmd[3], br.cmd[4]), br.arms, br.hand)
    except KeyboardInterrupt: print("\nstopped by the keyboard")
    finally:
        b.p.stop = 1                                                               # the drives play their sit down motion, the timers of the power box switch the motors off after 3 s
        for _ in range(200): b.wait(.02)
        b.p.run = 0; print("\nMotors are off. Turn the key back, then pull the battery plug before anybody reaches inside.")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("stand", "walk", "cup", "plate"): sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
