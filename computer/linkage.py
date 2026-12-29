#!/usr/bin/env python3
"""Exact geometry of the rod linkages, from the 3D model: which drive angle belongs to which joint angle.

Seven joints of the robot are not turned by their motor directly: waist pitch, both ankles (pitch and roll), both wrists (pitch and side).
The motor drives only know their own angle, so the computer converts. This file fits smooth surfaces to the exact solution and writes
linkage_tables.h for the C program and the angle ranges in drive units for the firmware.

    python linkage.py            # writes linkage_tables.h and prints how far the fit is off
"""
import os
import numpy as np
from scipy.optimize import brentq
D = np.pi / 180
Rx = lambda a: np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
Ry = lambda a: np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
Rz = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
V = lambda *a: np.array(a, float); n = np.linalg.norm
WRIST_TOP = 73.774                     # mm: ball of the piston above the wrist centre when the hand is straight


def root(f, near, span=1.6):
    x = np.arange(-span, span, .02); y = np.array([f(v) for v in x]); s = [brentq(f, x[i], x[i + 1]) for i in range(len(x) - 1) if y[i] * y[i + 1] < 0]
    return min(s, key=lambda v: abs(v - near))


def waist(q):
    """drive angle of motor F for the waist pitch q (forward is positive for both)"""
    lo = Rx(-q) @ V(57.4, 37.588, 13.68) + V(0, 0, 992); c = V(46, 0, 1130); p = V(57.4, 23.929, 1145.48); L = n(p - V(57.4, 37.588, 1005.68))
    return -root(lambda t: n(Rx(t) @ (p - c) + c - lo) - L, -1.53 * q, 2.6)


def ankle(q, r):
    """drive angles of the two calf motors for ankle pitch q and roll r"""
    C = V(92, 0, 90); foot = lambda x: Rx(q) @ Ry(-r) @ (x - C) + C
    piv = V(92, -10, 392.6); u = V(92, -34, 392.6); low = foot(V(92, -24, 90)); L = n(u - V(92, -24, 90)); b = brentq(lambda b: n(Rx(b) @ (u - piv) + piv - low) - L, q - .5, q + .5)
    lp = Rx(b) @ (V(111.4, -10, 370.6) - piv) + piv; a = V(114, 15, 373.2); l = n(a - V(111.4, -10, 370.6)); c = V(92, 15, 358); t = root(lambda t: n(Rz(t) @ (a - c) + c - lp) - l, q)
    pr = V(76, 0, 204); k = V(97, 0, 204); lo = foot(V(113, 0, 90)); L = n(k - V(113, 0, 90)); br = root(lambda b: n(Ry(-b) @ (k - pr) + pr - lo) - L, r, 1.2)
    lp = Ry(-br) @ (V(76, -11, 224) - pr) + pr; a = V(92, -11, 224); c = V(92, 9, 235.5); return t, -root(lambda t: n(Rz(t) @ (a - c) + c - lp) - 16, -r)


def wrist(p, s):
    """travel of the two rods in units of 10 mm, up is positive, for wrist pitch p and side s. Rod a is on the robot's left side of the forearm, rod b on the right"""
    R = Ry(p) @ Rx(s); o = []
    for y in (1, -1): e = R @ V(-12.951, y * 8.3, -1.133); d = V(0, y * 12.7, 0) - e; L2 = 12.951 ** 2 + 4.4 ** 2 + (WRIST_TOP + 1.133) ** 2; o.append((e[2] + np.sqrt(L2 - d[0] ** 2 - d[1] ** 2) - WRIST_TOP) / 10)
    return tuple(o)


def grids():
    q = np.linspace(-23, 63, 80) * D; w = np.array([[a, 0, waist(a), 0] for a in q])
    a = np.array([[p, r, *ankle(p, r)] for p in np.linspace(-41, 36, 34) * D for r in np.linspace(-21, 21, 19) * D])
    h = np.array([[p, s, *wrist(p, s)] for p in np.linspace(-63, 63, 64) * D for s in np.linspace(-36, 36, 31) * D if abs(p) + 1.2 * abs(s) < 66 * D]); return dict(waist=w, ankle=a, wrist=h)


N = 11                                  # powers 0 to 10 of the first angle alone, products up to the sixth power
def fit(G):
    ex = [(i, j) for i in range(N) for j in range(N) if (i + j < 7 and np.ptp(G[:, 1]) > 0) or j == 0]; A = np.array([G[:, 0] ** i * G[:, 1] ** j for i, j in ex]).T; T = np.zeros((2, N, N))
    for k in (0, 1):
        c = np.linalg.lstsq(A, G[:, 2 + k], rcond=None)[0]
        for (i, j), v in zip(ex, c): T[k, i, j] = v
    return T, np.abs(A @ np.array([[T[k, i, j] for i, j in ex] for k in (0, 1)]).T - G[:, 2:]).max(0)


def ev(T, q, r): return np.einsum("kij,i...,j...->k...", T, np.array([np.asarray(q, float) ** i for i in range(N)]), np.array([np.asarray(r, float) ** i for i in range(N)]))
def tables(): G = grids(); return {k: fit(g) for k, g in G.items()}


def ranges(T):
    """range of every such drive over the whole travel of its joints, with 1 percent to spare"""
    m = lambda n, p, r: [(float(e.min()), float(e.max())) for e in ev(T[n][0], p, r)]; P, R = [x.ravel() for x in np.meshgrid(np.linspace(-40, 35, 60) * D, np.linspace(-20, 20, 40) * D)]
    a = np.linspace(-62, 62, 249) * D; s = np.minimum((62 * D - abs(a)) / 1.2, 35 * D); return dict(waist=m("waist", np.linspace(-20, 60, 81) * D, 0 * np.zeros(81))[0], ankle_pitch=m("ankle", P, R)[0], ankle_roll=m("ankle", P, R)[1], rod=m("wrist", np.r_[a, a], np.r_[s, -s])[0])


if __name__ == "__main__":
    T = tables(); o = ["/* Made by linkage.py from the geometry of the 3D model. drive = sum of c[i][j] * q1^i * q2^j */", "#pragma once", f"#define LN {N}", "typedef struct { double c[2][LN][LN]; } map_t;"]
    for k, (t, e) in T.items():
        o.append(f"static const map_t MAP_{k.upper()} = {{{{" + ",\n".join("{" + ",".join("{" + ",".join(f"{v:.9g}" for v in row) + "}" for row in m) + "}" for m in t) + "}};"); print(f"{k:6s} largest difference between fit and geometry: {np.degrees(e[0]) if k != 'wrist' else e[0] * 10:.4f} {np.degrees(e[1]) if k != 'wrist' else e[1] * 10:.4f} {'mm' if k == 'wrist' else 'deg'}")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "linkage_tables.h"), "w").write("\n".join(o) + "\n"); print({k: (round(a, 3), round(b, 3)) for k, (a, b) in ranges(T).items()})
