#!/usr/bin/env python3
"""First set-up of the motors. Everything a new board has to learn is found here and stored in the board:

    python set_up.py drive 17           joint motor, on the bench or in the robot, able to turn a little: phase order, angle offset, directions
    python set_up.py zero left_knee 5   the joint stands at 5 degrees by the angle gauge (joints with rods: give both angles, pitch first)
    python set_up.py rod 26             wrist screw, before its rod is pinned to the hand: also finds the lower stop and fills the position table
    python set_up.py finger left 5      one hand motor
    python set_up.py list               what is set up already

The power box must be on and the start button pressed (green light), the stop button within reach.
A person answers two questions per motor: the program cannot see which way a part moved.
"""
import math, sys
import numpy as np
from panel import NODE_OF, NJ, STATE
NODES = ["waist_yaw", "waist_roll", "waist_pitch", "neck_yaw"] + [f"{s}_{j}" for s in ("left", "right") for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw")] + [f"{s}_{j}" for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")] + [f"{s}_wrist_rod_{c}" for s in ("left", "right") for c in "ab"]
JOINTS = ["waist_yaw", "waist_roll", "waist_pitch", "neck_yaw"] + [f"{s}_{j}" for s in ("left", "right") for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw", "wrist_pitch", "wrist_side")] + [f"{s}_{j}" for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")]
AMP = dict(L=25, F=25, M=20, S=12, XS=1.8, W=.8)          # A: enough to turn the free motor against its gear friction, less than it stands for ever
KIND = ["S", "M", "F", "XS"] + ["M", "M", "S", "M", "XS"] * 2 + ["F", "M", "S", "L", "M", "S"] * 2 + ["W"] * 4
FINGERS = ["thumb turn", "thumb lift", "thumb bend", "thumb end"] + [f"{f} {m}" for f in ("index", "middle", "ring", "little") for m in ("swing", "bend", "curl")]


def drive(bot, n, positive):
    """positive(): asks which way the output has to be moved by hand; returns +1 if the reading went up when the joint moved in its positive direction, else -1"""
    r = bot.drive(n, "PING")
    if r is None: return "no answer: power, plug or node number"
    if KIND[n] != "W" and not bot.drive(n, "SET", 1, positive(n))[0]: return "refused: the drive is not at rest"
    for _ in range(2):
        r = bot.drive(n, "CALIBRATE", 0, AMP[KIND[n]])
        if r and r[0]: break
    else: return "calibration does not start: press the start button first"
    for _ in range(120):
        bot.wait(.1); r = bot.drive(n, "PING")
        if r[0] != 5: break
    if not (r[3] & 2): return "calibration failed: motor blocked, or one of its three wires open"
    return None if bot.drive(n, "SAVE")[0] else "not saved"


def rod(bot, n):
    e = drive(bot, n, None)
    if e: return e
    if not bot.drive(n, "HOME")[0]: return "cannot look for the stop"
    for _ in range(100):
        bot.wait(.1)
        if not bot.drive(n, "PING")[3] & 8: break
    if abs(bot.drive(n, "PING")[1] + 1.041) > .02: return "lower stop not found"
    if not bot.drive(n, "SWEEP")[0]: return "cannot fill the position table"
    for _ in range(150):
        bot.wait(.1)
        if not bot.drive(n, "PING")[3] & 4: break
    r = bot.drive(n, "PING")
    if abs(r[1]) < 1.2: return f"stopped on the way at {r[1] * 10:.1f} mm"
    return None if bot.drive(n, "SAVE")[0] else "not saved"


def zero(bot, joint, degrees, drives_of):
    """degrees: joint angle by the gauge. drives_of: joint angles -> drive angles (link.c or linkage.py)"""
    i = JOINTS.index(joint); q = np.zeros(NJ); q[i] = math.radians(degrees[0]); pair = {"waist_pitch": None, "ankle_pitch": 1, "ankle_roll": -1}.get(joint.replace("left_", "").replace("right_", ""), 0)
    if pair: q[i + pair] = math.radians(degrees[1]); q[i], q[i + pair] = (q[i], q[i + pair]) if pair > 0 else (math.radians(degrees[1]), math.radians(degrees[0]))
    if "wrist_pitch" in joint or "wrist_side" in joint: return "the wrist rods find their own zero: use rod"
    n = NODE_OF[i]; r = bot.drive(n, "ZERO", 0, float(drives_of(q)[n]))
    if not r or not r[0]: return "refused: stop the robot first, and calibrate the motor before its zero"
    return None if bot.drive(n, "SAVE")[0] else "not saved"


def finger(bot, side, i, positive, moved, measured):
    """positive(side, i): does the sensor count up when the finger closes? moved(side, i): did the side swing go towards the thumb? measured(side, i): angle by the gauge, rad"""
    swing = i in (4, 7, 10, 13); f = lambda op, a=0.: (lambda r: r if op == "PING" or r is None else (r[3], *r[1:]))(bot.finger(side, i, op, a))
    if f("PING") is None: return "no answer: power, plug or number of the hand block"
    if not f("SET", 1. if swing else positive(side, i))[0]: return "refused: the motor is not at rest"
    if not f("CALIBRATE")[0]: return "calibration does not start: press the start button first"
    bot.wait(3.3); r = f("PING")
    if not r[3] >> 8 & 1: return "calibration failed: motor blocked, a phase open, or a Hall sensor silent"
    if swing:
        f("HOME"); bot.wait(.25)
        if not moved(side, i): bot.wait(2.5); f("SET", -1.); f("HOME"); bot.wait(.25)
        bot.wait(2.5)
    if not f("ZERO", measured(side, i))[0]: return "zero refused"
    return None if f("SAVE")[0] else "not saved"


def ask_sign(n): input(f"{NODES[n]}: let go of everything. Enter."); return +1. if input("Turn the joint by hand in its positive direction (table in the manual). Did the number on the screen go up? [y/n] ").lower().startswith("y") else -1.


if __name__ == "__main__":
    from panel import Real; import linkage
    if len(sys.argv) < 2: sys.exit(__doc__)
    bot = Real(); bot.p.setup = 1; c, a = sys.argv[1], sys.argv[2:]; T = linkage.tables()
    def drives_of(q):
        d = np.zeros(NJ)
        for i, n in enumerate(NODE_OF): d[n] = q[i]
        d[2] = linkage.ev(T["waist"][0], q[2], 0)[0]
        for i in (22, 28): d[NODE_OF[i]], d[NODE_OF[i + 1]] = linkage.ev(T["ankle"][0], q[i], q[i + 1])
        return d
    try:
        if c == "list":
            for n in range(NJ): r = bot.drive(n, "PING"); print(f"{n:2d} {NODES[n]:22s} {'silent' if r is None else STATE[r[0]] + (', set up' if r[3] & 1 else ', NOT set up') + f', angle {math.degrees(r[1]):.1f}'}")
            for s in (0, 1):
                for i in range(16): r = bot.finger(s, i, "PING"); print(f"{('left', 'right')[s]:5s} {i:2d} {FINGERS[i]:14s} {'silent' if r is None else ('set up' if r[3] >> 9 & 1 else 'NOT set up') + f', angle {math.degrees(r[1]):.1f}'}")
        else:
            e = drive(bot, int(a[0]), ask_sign) if c == "drive" else rod(bot, int(a[0])) if c == "rod" else zero(bot, a[0], [float(v) for v in a[1:]], drives_of) if c == "zero" else finger(bot, ("left", "right").index(a[0]), int(a[1]), lambda s, i: 1. if input("Bend the finger by hand. Did the number go up? [y/n] ") == "y" else -1., lambda s, i: input("Did the finger first swing towards the thumb? [y/n] ") == "y", lambda s, i: math.radians(float(input("Angle of the joint by the gauge, degrees: "))))
            print(e or "done and stored")
    finally: bot.p.setup = 0
