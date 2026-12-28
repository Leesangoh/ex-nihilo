"""A robot that follows a timetable (seconds of the film shot): turns, height and lean of the body, both arms, the right hand's fingers, and for a
stretch of time a learned pick. Legs and waist are kept in balance by the trained body controller, everything else happens by contact.
World = one kitchen, as in walk/: x into the counter, y left, dishwasher at y -.66..-.06. mirror=True builds the kitchen mirrored, for jobs done with the left hand."""
import os, sys, math, json
os.chdir('WORK/wt_heavy' if os.path.isdir('WORK/wt_heavy') else os.environ['WT']); sys.path.insert(0, os.getcwd())
import mujoco, numpy as np, torch
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import walk.cup_plan as cp
from walk.cup_plan import torso, fk, wrist, WMAX, LO, HI, REST, OPEN, CMD, FLIP
from walk.body import BodyRobot, H0, base_pose, ARM_SPEED
from walk.cfg import Cfg
from walk.jobs import JOBS, STAND, STAND_Z, axis_quat
from walk.robot import ROOT
from whole_cup import Net
RES = os.environ.get('RES', 'WORK/out/walk_training_results/'); PDT, SUB, KY = .02, 4, .025; I = json.load(open(cp.META)); HX, HZ, LEN = -.005, .115, .70
torch.set_num_threads(1); Z3 = np.array([0, 0, 1.])
RY = lambda a: np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
SG = np.array([1., -1., -1., 1., -1., 1., -1.])


def keys(K, t, smooth=True):
    """value at time t of a table [(time, value), ...]"""
    T = [k[0] for k in K]; i = int(np.clip(np.searchsorted(T, t) - 1, 0, max(len(K) - 2, 0)))
    if len(K) == 1: return np.asarray(K[0][1], float)
    u = np.clip((t - T[i]) / max(T[i + 1] - T[i], 1e-6), 0, 1); u = u * u * (3 - 2 * u) if smooth else u; return np.asarray(K[i][1], float) * (1 - u) + np.asarray(K[i + 1][1], float) * u


def ik(P, base, hl=None, x0=None, n=4, seed=0, side=1, wy=0.):
    """arm angles (and height, lean if hl is None) that bring the hand to world pose P for a robot at base (x, y, yaw); side -1: left hand"""
    R0 = RY(-base[2] - wy); p = R0 @ (np.asarray(P[0], float) - [base[0], base[1], 0]); R = R0 @ P[1]
    if side < 0: M = np.diag([1, -1, 1]); p = M @ p; R = M @ R @ M
    p = p + [cp.PX, cp.PY, 0]; rng = np.random.default_rng(seed); lo = np.r_[.56, 0, LO + .03]; hi = np.r_[.775, .87, HI - .03]; best = None
    if hl is not None: lo[:2] = np.array(hl) - 1e-4; hi[:2] = np.array(hl) + 1e-4
    def f(x):
        t, Q = fk(x[0], x[1], x[2:]); reg = np.r_[(x[0] - .775) * .02, x[1] * .006, (x[2:] - REST) * .002, .3 * max(0., wrist(x[2:]) - WMAX)]
        if x0 is not None: reg = np.r_[reg, (x - x0) * .004]
        return np.r_[t - p, .12 * Ro.from_matrix(Q.T @ R).as_rotvec(), reg]
    for k in range(n):
        s = x0 if (k == 0 and x0 is not None) else np.r_[rng.uniform(.6, .77), rng.uniform(0, .7), rng.uniform(LO, HI) * .6 + .4 * REST]; r = least_squares(f, np.clip(s, lo + 1e-5, hi - 1e-5), bounds=(lo, hi), max_nfev=80)
        if best is None or r.cost < best.cost: best = r
    x = best.x; t, Q = fk(x[0], x[1], x[2:]); return x, 1000 * np.linalg.norm(t - p), math.degrees(np.linalg.norm(Ro.from_matrix(Q.T @ R).as_rotvec()))


def model(mirror=False, door=False, rack=True, job='cup', counter=True):
    s = mujoco.MjSpec.from_file(JOBS[job]['xml']); f = -1. if mirror else 1.
    for g in s.geoms:
        n = g.name
        if n in ('counter', 'sinkfaucet') or n.startswith(('rack', 'rail')) or (g.parent.name == 'world' and n != 'floor'):
            g.pos = [g.pos[0], f * g.pos[1], g.pos[2]]
            if (n.startswith(('rack', 'rail', 'tine')) or n == 'door') and not rack: g.contype = 0; g.conaffinity = 0
    if door:
        b = s.worldbody.add_body(name='door', pos=[HX, -.36 * f, HZ]); b.add_joint(name='door', type=mujoco.mjtJoint.mjJNT_HINGE, axis=[0, -1, 0], range=[0, np.pi / 2], limited=True, damping=door.get('damp', 7.), frictionloss=door.get('fric', 5.), stiffness=door.get('k', 12.5)); b.add_geom(name='door', type=mujoco.mjtGeom.mjGEOM_BOX, size=[.015, .296, LEN / 2], pos=[0, 0, LEN / 2], mass=6., contype=4, conaffinity=0, friction=[.4, .005, .0001], condim=3)
    s.option.impratio = 4; s.option.iterations = 20; s.memory = 2 ** 25; return s.compile()


_N = {}
def nets(job):
    if 'body' not in _N: b = torch.load(RES + 'body_controller.pt', map_location='cpu', weights_only=True); _N['body'] = Net(b['net']), Cfg().update(b['cfg'])
    if job not in _N: k = torch.load(RES + ('cup_policy_whole_body.pt' if job == 'cup' else 'plate_policy.pt'), map_location='cpu', weights_only=True); _N[job] = Net(k['net']), Cfg().update(k['cfg'])
    return _N['body'], _N[job]


def run(m, T, base, body, right, left, fingers, vel=None, pick=None, door0=None, lead=3.0, seed=0, rough=.3, job='cup', wy=None, obj=None, kp=1., rec0=0.):
    """T s of film after lead s of getting ready. body: [(t, (height, lean))], right/left: [(t, 7 angles)], fingers: [(t, 16)], vel: [(t, (vx, vy, turn))] held steps,
    pick: dict(plan rows, t0 = film time of row 0, i0, i1 rows played), wy: [(t, waist turn)]. Returns joint positions every 20 ms from film time 0."""
    R = BodyRobot(); (bn, bc), (cn, cc) = nets(job); r = np.random.default_rng(seed); U = lambda s, *k: s * rough * r.uniform(-1, 1, k or None); J = lambda n: m.joint(n).id
    bq = np.array([m.jnt_qposadr[J(n)] for n in R.names]); bv = np.array([m.jnt_dofadr[J(n)] for n in R.names]); ba = np.array([m.actuator(n).id for n in R.names]); ha = np.array([m.actuator(f'm{i}').id for i in range(16)]); jh = [m.actuator_trnid[a, 0] for a in ha]; hq = np.array([m.jnt_qposadr[j] for j in jh]); hr = m.jnt_range[jh]; cq = int(m.jnt_qposadr[J('cup')]); W, TR = m.body('right_wrist_side').id, m.body('waist_pitch').id
    rarm, larm = R.arm[1], R.arm[0]; seen = [i for i, a in enumerate(R.names) if 'neck' not in a]; lo, hi = np.array([j['lo'] for j in I['arm']]), np.array([j['hi'] for j in I['arm']]); d = mujoco.MjData(m); mujoco.mj_resetData(m, d)
    yaw0 = base[2]; d.qpos[:7] = [base[0], base[1], .785, math.cos(yaw0 / 2), 0, 0, math.sin(yaw0 / 2)]; d.qpos[bq] = R.q0; d.qpos[bq[rarm]] = keys(right, -lead); d.qpos[bq[larm]] = keys(left, -lead); d.qpos[hq] = keys(fingers, -lead); dq = m.jnt_qposadr[J('door')] if door0 is not None else None
    if dq is not None: d.qpos[dq] = door0
    if pick is not None: P = pick['P']; d.qpos[cq:cq + 7] = [P[0, 27], P[0, 28], P[0, 29] + .001, *axis_quat(P[0, 30:33], r.uniform(-3, 3) if job == 'cup' else pick.get('spin', 0.))]
    elif obj is not None: d.qpos[cq:cq + 7] = obj
    else: d.qpos[cq:cq + 7] = [.5, 5., .2, 1, 0, 0, 0]
    if job == 'plate' and pick is not None: k = m.body('stand').mocapid[0]; Y = RY(pick.get('turn', 0.)); d.mocap_pos[k] = [*(P[0, 27:29] + (Y @ [STAND[0], STAND[1], 0])[:2]), STAND_Z]; a_ = pick.get('turn', 0.); d.mocap_quat[k] = [math.cos(a_ / 2), 0, 0, math.sin(a_ / 2)]
    if pick is None and obj is None: m.geom_contype[[g for g in range(m.ngeom) if m.geom_bodyid[g] == m.body('cup').id]] = 0; d.qpos[cq + 2] = 1.; m.body_gravcomp[m.body('cup').id] = 1.
    mujoco.mj_forward(m, d); zero = U(.008, R.n); a = np.zeros(R.na); at = np.stack([keys(left, -lead), keys(right, -lead)]); cmd = np.array([0, 0, 0, H0, 0.]); phase = -.35; ph0 = phase; eh = el = ey = er = 0.; ca = np.zeros(23); sp = np.array(ARM_SPEED) * PDT; tgt = R.q0.copy(); out = []; yref = yaw0; F = np.array([-1., 1., -1.]); hold = np.zeros(R.n); c0 = None; info = dict(up=True)
    s1, s2 = U(.004, 3), U(.004, 3); hand = keys(fingers, -lead).astype(float); m0 = 2 * math.pi * PDT / bc.period

    def frame():
        w, x, y, z = d.qpos[3:7]; g = -np.array([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]); jq = d.qpos[bq] - R.q0; jq[R.ix['waist_yaw']] -= ey + twist; jq[R.ix['waist_roll']] -= er; jv = d.qvel[bv]; mv = float(np.abs(cmd[:3]).sum() > 0)
        return np.concatenate([(d.qvel[3:6] + U(.1, 3)) * .25, g + U(.02, 3), cmd[:3], [(cmd[3] - H0) * 4, cmd[4], math.sin(phase) * mv, math.cos(phase) * mv], (jq + zero + U(.01, R.n))[seen], (jv + U(.3, R.n))[seen] * .05, (at - R.hang).ravel(), a])
    twist = 0.; H = [frame()] * 3; N = int(round((lead + T) / PDT))
    for k in range(N):
        t = k * PDT - lead; h, l = keys(body, t); X = d.body(TR); M = X.xmat.reshape(3, 3); q = d.qpos[3:7]; yb = math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2] ** 2 + q[3] ** 2)); fw = np.array([math.cos(yb), math.sin(yb), 0]); tl = math.asin(np.clip(M[:, 2] @ fw, -1, 1)); v = np.zeros(3) if vel is None else np.asarray(next((b for a_, b in reversed(vel) if t >= a_), (0, 0, 0)), float)
        moving = np.abs(v).sum() > 0; cmd[:3] = v
        if moving: yref = yref + v[2] * PDT; phase = (phase + m0) % (2 * math.pi)
        tz = h + .162 * math.cos(l / 2); k_ = 0. if moving else .03; eh = np.clip(eh + k_ * (tz - X.xpos[2]), -.04, .04); el = np.clip(el + k_ * (l - tl), -.15, .15)
        cmd[3] += np.clip(np.clip(h + eh, .55, .785) - cmd[3], -.0055, .0055); cmd[4] += np.clip(np.clip(l + el, -.1, .9) - cmd[4], -.018, .018)
        if moving: cmd[2] = v[2] + np.clip(1.5 * ((yref - yb + math.pi) % (2 * math.pi) - math.pi), -.3, .3)
        a = np.clip(bn(np.concatenate(H)), -6, 6); ref = base_pose(R, torch.tensor(float(cmd[3])), torch.tensor(float(cmd[4])), torch.tensor(R.q0, dtype=torch.float32)).numpy().astype(float)
        if moving:
            s_, s0 = math.sin(phase), math.sin(math.pi * (.5 - bc.swing)); lf = np.maximum([(s_ - s0) / (1 - s0), (-s_ - s0) / (1 - s0)], 0) * bc.gait_ff
            for i, sd in enumerate(('left', 'right')):
                for j, c in (('hip_pitch', -1.), ('knee', 2.), ('ankle_pitch', -1.)): ref[R.ix[f'{sd}_{j}']] += c * lf[i]
        ref[R.act] += a * R.act_scale; tw = 0. if wy is None else float(keys(wy, t)); twist = tw; yt = math.atan2(M[1, 0], M[0, 0]) if abs(M[2, 0]) < .99 else yb; rl = math.asin(np.clip(M[2, 1], -1, 1))
        if not moving: ey = np.clip(ey - KY * ((yt - yref - tw + math.pi) % (2 * math.pi) - math.pi), -.35, .35); er = np.clip(er - KY * .5 * rl, -.1, .1)
        ref[R.ix['waist_yaw']] += ey + tw; ref[R.ix['waist_roll']] += er; aim = keys(right, t); hand = keys(fingers, t)
        if pick is not None and t >= pick['t0'] - .6:
            i = int(np.clip(round((t - pick['t0']) / PDT) + pick['i0'], pick['i0'], len(P) - 12)); p, p1, p8 = P[i], P[i + 1], P[i + 8]; Q = d.xmat[W].reshape(3, 3) * F; hp = d.xpos[W]; o7 = d.qpos[cq:cq + 7]; ax = d.xmat[m.body('cup').id].reshape(3, 3)[:, 2]; L = lambda v: Q.T @ v; aq = d.qpos[bq[rarm]]; av = d.qvel[bv[rarm]]; ph = min(i, pick['n'] - 1) / pick['n'] * 2 * math.pi
            o = np.concatenate([aq + zero[rarm] + U(.005, 7), (av + U(.2, 7)) * .2, d.qpos[hq] + U(.02, 16), (p[4:11] - aq) * 4, p[11:27], (p8[4:11] - p[4:11]) * 4, [(X.xpos[2] - p[2]) * 10, (tl - p[3]) * 10], (L(o7[:3] - hp) + s1 + U(.003, 3)) * 8, L(ax) + U(.03, 3), (L(p[27:30] - hp) + s2 + U(.003, 3)) * 8, L(p[30:33]), (L(p8[27:30] - hp) + s2 + U(.003, 3)) * 8, L(p8[30:33]), [math.sin(ph), math.cos(ph)], ca])
            ca = np.clip(cn(o), -5, 5); f_ = 1.
            if pick.get('freeze') and i >= pick['freeze']: c0 = ca.copy() if c0 is None else c0; ca = c0.copy()
            u = np.clip((t - pick['t0'] + .6) / .6, 0, 1); aim = aim * (1 - u) + u * np.clip(p1[4:11] + ca[:7] * cc.cup_arm, lo, hi); hand = np.clip(p1[11:27] + ca[7:] * cc.cup_hand, hr[:, 0], hr[:, 1])
        x = max(abs(aim[5]) + 1.2 * abs(aim[6]), 1e-6); aim = aim.copy(); aim[5:7] *= min(1., math.radians(62) / x); goal = np.stack([keys(left, t), aim]); at = at + np.clip(goal - at, -sp, sp) if (pick is None or t < pick['t0']) else np.stack([at[0] + np.clip(goal[0] - at[0], -sp, sp), aim]); ref[R.arm.ravel()] = at.ravel(); tgt = np.clip(ref, R.lo, R.hi)
        for s in range(SUB):
            hold[R.arm.ravel()] = d.qfrc_bias[bv[R.arm.ravel()]]; jq, jv = d.qpos[bq], d.qvel[bv]; tau = R.kp * (tgt - jq - zero) - R.kd * jv + hold; lim = R.peak * np.clip((R.v0 - np.sign(tau) * jv) / (R.v0 - R.v_peak), 0, 1); lim[rarm[6]] = min(lim[rarm[6]], np.interp(math.degrees(jq[rarm[5]]), I['wrist']['deg'], I['wrist']['side_peak'])); d.ctrl[ba] = np.clip(tau, -lim, lim) - np.where(np.isin(np.arange(R.n), rarm), 0, R.friction * np.tanh(jv / R.vs)); d.ctrl[ha] = hand
            if dq is not None and t < -.02: d.qpos[dq] = door0; d.qvel[m.jnt_dofadr[J('door')]] = 0
            mujoco.mj_step(m, d)
        if t >= -rec0 - 1e-9: out.append(d.qpos.copy())
        if d.qpos[2] < .4 or not np.isfinite(d.qpos[2]): info['up'] = False; break
        H = [frame()] + H[:2]
    info.update(yaw=yb, base=d.qpos[:2].round(3).tolist(), obj=d.qpos[cq:cq + 3].round(3).tolist(), door=None if dq is None else float(np.degrees(d.qpos[dq])), dq=dq, cq=cq); return np.array(out), info
