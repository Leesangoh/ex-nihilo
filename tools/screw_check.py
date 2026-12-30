#!/usr/bin/env python3
"""Does every screw have material for its thread? Takes each single screw of the robot, looks at the half towards its tip and measures along how many mm
its thread is surrounded by another part. Screws with nuts or inserts, and motors that are drawn as outlines, are listed too and need a look by eye.

    pip install trimesh embreex;  python tools/screw_check.py built.json      # the .json that `model.export` of 3D Builds writes
"""
import re, sys
import numpy as np, trimesh
from assembly_check import load
W = {}
for k, m in load(sys.argv[1]).items():
    v, i = np.unique(np.round(m.vertices, 4), axis=0, return_inverse=True); W[k] = trimesh.Trimesh(v, i.ravel()[m.faces], process=True)
S = [k for k in W if re.match(r'set_|.*screws', k)]; P = {k: w for k, w in W.items() if k not in S}; box = {k: w.bounds for k, w in P.items()}
a = np.linspace(0, 2 * np.pi, 16, endpoint=False); n = 0; short = []
for s in S:
    for c in W[s].split(only_watertight=False):
        I, V = c.principal_inertia_components, c.principal_inertia_vectors; ax = V[int(np.argmin([abs(I[1] - I[2]), abs(I[0] - I[2]), abs(I[0] - I[1])]))]; o = c.centroid
        h = (c.vertices - o) @ ax; r = np.linalg.norm(c.vertices - o - np.outer(h, ax), axis=1); L = np.ptp(h)
        if L < 2: continue
        lo, hi = r[h < h.min() + .6].max(), r[h > h.max() - .6].max(); rs = min(lo, hi); tip, up = (h.min(), 1) if lo <= hi else (h.max(), -1)      # the thin end is the tip
        b = np.cross(ax, [0, 1, 0] if abs(ax[0]) > .9 else [1, 0, 0]); b /= np.linalg.norm(b); q = np.cross(ax, b); ys = np.arange(.25, L / 2, .5); best = (0, 'nothing')
        ring = np.concatenate([o + ax * (tip + up * y) + (rs * 1.35 + .1) * (np.outer(np.cos(a), b) + np.outer(np.sin(a), q)) for y in ys])
        for k, w in P.items():
            if (box[k][0] - 3 > c.bounds[1]).any() or (box[k][1] + 3 < c.bounds[0]).any(): continue
            best = max(best, (.5 * w.contains(ring).reshape(len(ys), -1).mean(1).sum(), k))
        n += 1
        if best[0] < min(rs * 1.77, L * .4): short.append((s, f'd {rs * 2.36:.1f} mm', f'length with head {L:.1f}', f'grip {best[0]:.1f} mm in {best[1]}', o.round(0).tolist()))
print(n, 'screws,', len(short), 'with a short grip')
for x in short: print(*x)
