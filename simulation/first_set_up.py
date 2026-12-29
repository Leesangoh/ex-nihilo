#!/usr/bin/env python3
"""Sets up a new robot in the simulation with computer/set_up.py: random wire order, sensor offsets and directions, as after soldering. Writes setup.bin.

    python first_set_up.py [seed]
"""
import math, os, sys
import numpy as np
from virtual import Virtual, H, NJ, NODE_OF
import set_up as S, linkage


def build(seed=1, gauge=.15, out=None, say=print):
    """gauge: largest error of the angle gauge, degrees"""
    b = Virtual(seed); r = np.random.default_rng(seed); b.p.setup = 1; b.switch(key=True); b.wait(3.); say(f"key on: bus {b.info()['bus']:.1f} V, power box state {b.info()['box']} (3 is ready)"); b.switch(start=True); b.wait(.3); b.switch(start=False); assert b.info()["box"] == 4, b.info()
    import ctypes as C; from virtual import _L; _L.world_nudge.argtypes = [C.c_void_p, C.c_int, C.c_double]; _L.world_jdir.argtypes = [C.c_void_p, C.c_int]; _L.world_sdir.argtypes = [C.c_void_p, C.c_int]; bad = []
    for n in range(NJ):
        e = S.rod(b, n) if n >= 26 else S.drive(b, n, lambda k: float(_L.world_jdir(b.w, k)))
        if e: bad.append((S.NODES[n], e)); say("   ", S.NODES[n], e)
    say(f"joint motors set up: {NJ - len(bad)} of {NJ}")
    g = lambda: math.radians(gauge) * r.uniform(-1, 1); n0 = len(bad)
    for n in range(26):                                           # every zero with the drive angle that belongs to the gauge reading
        t = b.truth()[0][n]; x = b.drive(n, "ZERO", 0, float(t + g())); ok = x and x[0] and b.drive(n, "SAVE")[0]
        if not ok: bad.append((S.NODES[n], "zero")); say("   ", S.NODES[n], "zero", x)
    say(f"zeros set with a gauge that is up to {gauge} degrees off: {26 - len(bad) + n0} of 26")
    n1 = len(bad); start = {}
    for s in (0, 1):
        for i in range(16):
            def moved(s_, i_): q = b.truth()[1][16 * s_ + i_]; return q > start.get((s_, i_), 0)
            start[s, i] = b.truth()[1][16 * s + i]; e = S.finger(b, s, i, lambda s_, i_: float(_L.world_sdir(b.w, 16 * s_ + i_)), moved, lambda s_, i_: float(b.truth()[1][16 * s_ + i_] + g()))
            if e: bad.append((s, S.FINGERS[i], e)); say("   ", s, S.FINGERS[i], e)
    say(f"hand motors set up: {32 - len(bad) + n1} of 32"); raw = b.saved(); b.p.setup = 0
    if out: open(out, "wb").write(raw)
    return raw, bad


if __name__ == "__main__":
    import time; t = time.time(); raw, bad = build(int(sys.argv[1]) if len(sys.argv) > 1 else 1, out=os.path.join(H, "setup.bin")); print(f"{len(bad)} problems, {time.time() - t:.0f} s of computing"); sys.exit(bool(bad))
