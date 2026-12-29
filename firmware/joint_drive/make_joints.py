#!/usr/bin/env python3
"""Writes the joint ranges and the stop motion in joints.h. A drive knows only the angle of its own motor, so the joints that are moved
through rods (waist pitch, ankles, wrists) get their numbers converted by computer/linkage.py.

    python make_joints.py
"""
import os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "computer")); import linkage as L
import xml.etree.ElementTree as ET
T = L.tables(); R = L.ranges(T); lim = {j.get("name"): [float(v) * L.D for v in j.get("range").split()] for j in ET.parse(os.path.join(H, "..", "..", "training", "robot", "reach.xml")).iter("joint") if j.get("range")}
MOTOR = dict(waist_yaw="S", waist_roll="M", waist_pitch="F", neck_yaw="XS", shoulder_pitch="M", shoulder_roll="M", shoulder_yaw="S", elbow="M", wrist_yaw="XS", hip_pitch="F", hip_roll="M", hip_yaw="S", knee="L", ankle_pitch="M", ankle_roll="S")
PEAK = dict(L=366, F=280, M=192, S=59, XS=13)      # Nm at the motor output
# sit down motion in joint angles at 0.55, 1.1, 1.65, 2.2 s: hardware/electronics/simulation/sitdown.py. Waist, hip, knee, ankle, shoulder pitch
SIT = dict(waist_pitch=(.079, .407, .224, .098), hip_pitch=(-1.358, -1.977, -1.641, -1.138), knee=(1.222, 2.064, 2.064, 2.064), ankle_pitch=(-.668, -.668, -.379, .142), shoulder_pitch=(-1.124, 1.017, 1.017, -.251))
ORDER = ["waist_yaw", "waist_roll", "waist_pitch", "neck_yaw"] + [f"{s}_{j}" for s in ("left", "right") for j in ("shoulder_pitch", "shoulder_roll", "shoulder_yaw", "elbow", "wrist_yaw")] + [f"{s}_{j}" for s in ("left", "right") for j in ("hip_pitch", "hip_roll", "hip_yaw", "knee", "ankle_pitch", "ankle_roll")]
f = lambda v: f"{v + 0.:.3f}f".replace("-0.000", "0.000"); rows = []
for n in ORDER:
    k = n.replace("left_", "").replace("right_", ""); m = MOTOR[k]; a, b = lim[n]; q = SIT.get(k, (0, 0, 0, 0)); kp, kd = 2 * PEAK[m], .06 * PEAK[m]; top = 140 if k == "waist_pitch" else PEAK[m]      # the waist bearing carries 140 Nm of motor torque
    if k in ("waist_pitch", "ankle_pitch", "ankle_roll"):
        mp, i, rk = ("waist", 0, "waist") if k == "waist_pitch" else ("ankle", int(k == "ankle_roll"), k); a, b = R[rk]; g = lambda x: float(L.ev(T[mp][0], *((x, 0) if k != "ankle_roll" else (0, x)))[i]); q = [g(x) for x in q]; r = (g(.05) - g(-.05)) / .1; kp, kd = kp / r / r, kd / r / r
    if k == "waist_pitch": kp, kd = 280, 8.4
    rows.append(f'    {{"{n}", MOTOR_{m}, {{.q_min={f(a)},.q_max={f(b)},.tau_max={top}.f,.dir=1,.jdir=1,.stop_q={{{",".join(f(x) for x in q)}}},.stop_kp={kp:.0f}.f,.stop_kd={kd:.1f}f}}}},')
for s in ("left", "right"):
    for c in "ab": rows.append(f'    {{"{s}_wrist_rod_{c}", MOTOR_W, {{.q_min={f(R["rod"][0])},.q_max={f(R["rod"][1])},.tau_max=8.7f,.dir=1,.jdir=1,.stop_q={{0.000f,0.000f,0.000f,0.000f}},.stop_kp=20.f,.stop_kd=0.8f}}}},')
p = os.path.join(H, "joints.h"); t = open(p).read(); i = t.index("JOINTS[JOINT_COUNT] = {\n") + len("JOINTS[JOINT_COUNT] = {\n"); j = t.index("\n};", i); open(p, "w").write("/* Made by make_joints.py: ranges and stop motion in drive angles. The number of the line is the CAN node. The fuse table below is written by hand */\n" + t[t.index("#pragma once"):i] + "\n".join(rows) + t[j:])
