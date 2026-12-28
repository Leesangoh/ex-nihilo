"""What differs between the kitchen jobs: files, weights, and when the thing counts as put away."""
import os
import numpy as np
from walk.robot import ROOT

f = lambda n: os.path.join(ROOT, n)
# let: steps of the plan at which the hand opens and is open. From there on the learned correction is held and fades out over a second: it was
# never rewarded for a calm hand after the plate stands, and pulled away at 2 m/s
JOBS = dict(
    cup=dict(part=f("cup.xml"), xml=f("whole.xml"), lib=os.environ.get("CUP_LIB", f("cup_plans.npz")), mass=(.12, .25, .45), low=.5, let=None),
    plate=dict(part=f("plate.xml"), xml=f("whole_plate.xml"), lib=os.environ.get("PLATE_LIB", f("plate_plans.npz")), mass=(.30, .45, .60), low=.1, let=tuple(int(v) for v in os.environ.get("LET", "332,345").split(",")) if os.environ.get("LET") != "0" else None))
STAND = np.array([0., -.0311, 0.])                      # the draining stand's middle, seen from the middle of the plate that rests in it
STAND_Z = .9


def axis_quat(a, spin=0.):
    """turn that brings z onto axis a, w first; spin about that axis"""
    a = np.asarray(a, float); a = a / np.linalg.norm(a); w = 1 + a[2]; q = np.array([w, -a[1], a[0], 0.]) if w > 1e-6 else np.array([0, 1., 0, 0]); q /= np.linalg.norm(q); c, s = np.cos(spin / 2), np.sin(spin / 2)
    return np.array([q[0] * c - q[3] * s, q[1] * c + q[2] * s, q[2] * c - q[1] * s, q[3] * c + q[0] * s])


def done(job, pos, ax, speed, goal, tol=.04):
    """pos, ax: middle (or base) and axis of the thing; goal: last line of the plan (place 3, axis 3). Works on numpy numbers and torch rows"""
    d = pos - goal[..., :3]; flat = (d[..., 0] ** 2 + d[..., 1] ** 2) ** .5
    if job == "cup": return (flat < tol) & (ax[..., 2] < -.98) & (abs(d[..., 2]) < .012) & (speed < .1)
    return (abs(ax[..., 1]) > .88) & (abs(ax[..., 0]) < .15) & (abs(d[..., 0]) < .03) & (abs(d[..., 1]) < .021) & (abs(pos[..., 2] - .30) < .02) & (speed < .25)      # upright, in the slot it was meant for
