// The robot, its motors and the trained controller. Same order of operations as walk/body.py in the training code.
export const DT = 0.005, SUB = 4;
const clip = (v, a, b) => Math.max(a, Math.min(b, v)), { sin, cos, PI } = Math;

export function readPolicy(buf, layers) {
  const f = new Float32Array(buf), n = layers[0][1]; let p = 0;
  const take = k => f.subarray(p, p += k), mean = take(n), inv = take(n);
  return { mean, inv, L: layers.map(([o, i]) => ({ o, i, W: take(o * i), b: take(o), y: new Float32Array(o) })) };
}
function think(P, x) {
  let v = new Float32Array(x.length);
  for (let i = 0; i < v.length; i++) v[i] = clip((x[i] - P.mean[i]) * P.inv[i], -8, 8);
  P.L.forEach(({ o, i, W, b, y }, k) => {
    for (let r = 0, w = 0; r < o; r++) { let s = b[r]; for (let c = 0; c < i; c++) s += W[w++] * v[c]; y[r] = k < P.L.length - 1 && s < 0 ? Math.expm1(s) : s; }
    v = y;
  });
  return v;
}

// ---- small 3-vectors and column matrices
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const mul = (C, v) => [0, 1, 2].map(i => C[0][i] * v[0] + C[1][i] * v[1] + C[2][i] * v[2]);

/** the two arms, seen from the upper body */
// arms at ease: close to the body, palms turned to the thighs (nearest point of hand and thigh about 3 cm)
const REST = [[0, .12, .15, -.30, .98, 0, 0], [0, -.12, -.15, -.30, -.98, 0, 0]];
export class Arms {
  constructor(mj, m, R) {
    const B = ['left', 'right'].map((s, i) => R.arm[i].map(j => mj.mj_name2id(m, mj.mjtObj.mjOBJ_BODY.value, R.names[j]))), v3 = (a, b) => [a[3 * b], a[3 * b + 1], a[3 * b + 2]];
    this.p = B.map(a => a.map(b => v3(m.body_pos, b))); this.c = B.map(a => a.map(b => v3(m.body_ipos, b))); this.w = B.map(a => a.map(b => m.body_mass[b] * 9.81)); this.ax = B[0].map(b => { const a = v3(m.jnt_axis, m.body_jntadr[b]); return a.indexOf(1); });
    this.R = R; this.hand = [0, 0, -.09];
  }
  chain(s, a) {
    let C = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], t = [0, 0, 0]; const P = [], A = [], M = [];
    for (let k = 0; k < 7; k++) {
      t = add(t, mul(C, this.p[s][k])); const x = this.ax[k], i = (x + 1) % 3, j = (x + 2) % 3, c = cos(a[k]), n = sin(a[k]), N = []; A.push(C[x]); N[x] = C[x]; N[i] = C[i].map((v, q) => c * v + n * C[j][q]); N[j] = C[i].map((v, q) => -n * v + c * C[j][q]); C = N; P.push(t); M.push(add(t, mul(C, this.c[s][k])));
    }
    return { P, A, M, tip: add(t, mul(C, this.hand)), C };
  }
  /** torque that holds the arm's drawn weight */
  weigh(s, a, up) { const { P, A, M } = this.chain(s, a), T = []; let F = 0, S = [0, 0, 0]; for (let k = 6; k >= 0; k--) { const w = this.w[s][k]; F += w; S = add(S, M[k].map(v => v * w)); T[k] = dot(A[k], cross(S.map((v, i) => v - F * P[k][i]), up)); } return T; }
  /** joint goals that bring the hand to a point (damped least squares, stays inside the trained range) */
  reach(s, a, goal, down = null) {
    a = a.slice(); const lo = this.R.arm_lo[s], hi = this.R.arm_hi[s], rest = [-.5, s ? -.25 : .25, 0, -.9, 0, 0, 0];
    for (let n = 0; n < 24; n++) {
      const { P, A, tip } = this.chain(s, a), e = goal.map((v, i) => clip(v - tip[i], -.08, .08)), J = A.map((x, k) => cross(x, tip.map((v, i) => v - P[k][i]))), K = [0, 1, 2].map(i => [0, 1, 2].map(j => J.reduce((q, g) => q + g[i] * g[j], i === j ? .002 : 0)));
      const det = dot(K[0], cross(K[1], K[2])), y = [cross(K[1], K[2]), cross(K[2], K[0]), cross(K[0], K[1])], u = [0, 1, 2].map(i => (y[0][i] * e[0] + y[1][i] * e[1] + y[2][i] * e[2]) / det);
      a = a.map((v, k) => clip(v + dot(J[k], u) + (k > 3 ? .05 : .012) * (rest[k] - v), lo[k], hi[k]));
    }
    const tip = this.chain(s, a).tip; return { a, miss: Math.hypot(...goal.map((v, i) => v - tip[i])) };
  }
}

export class Walker {
  constructor(mj, xml, R, policy, start = [0, 0, 0]) {
    this.mj = mj; this.start = start; this.R = R; this.P = policy; this.m = mj.MjModel.from_xml_string(xml); this.d = new mj.MjData(this.m); this.n = R.names.length; this.arms = new Arms(mj, this.m, R); this.torso = mj.mj_name2id(this.m, mj.mjtObj.mjOBJ_BODY.value, 'waist_pitch');
    this.ix = Object.fromEntries(R.names.map((k, i) => [k, i])); this.F = 13 + 2 * R.seen.length + 14 + R.act.length; this.heat = new Float64Array(this.n); this.want = [0, 0, 0, R.h0, 0]; this.reset();
  }
  reset() {
    const { mj, m, d, R, start: [x, y, yaw] } = this; mj.mj_resetData(m, d); const q = d.qpos; q[0] = x; q[1] = y; q[2] = .785; q[3] = cos(yaw / 2); q[6] = sin(yaw / 2); R.q0.forEach((v, i) => q[7 + i] = v);
    mj.mj_forward(m, d); this.phase = -.35; this.a = new Float32Array(R.act.length); this.target = R.q0.slice(); this.k = 0; this.fell = this.limp = false; this.tau = new Float64Array(this.n); this.heat.fill(0); this.time = 0; this.moving = 0;
    this.cmd = [0, 0, 0, R.h0, 0]; this.armGoal = [null, null]; this.arm = R.hang.map(a => a.slice()); this.rest = REST; const f = this.frame(); this.hist = [f, f, f];
  }
  clock() { return [sin(this.phase) * this.moving, cos(this.phase) * this.moving]; }
  frame() {
    const { R, d, cmd } = this, q = d.qpos, v = d.qvel, [w, x, y, z] = [q[3], q[4], q[5], q[6]], f = new Float32Array(this.F); let p = 0; const put = u => { f[p++] = u; };
    for (let i = 3; i < 6; i++) put(v[i] * .25);
    put(-2 * (x * z - w * y)); put(-2 * (y * z + w * x)); put(-(1 - 2 * (x * x + y * y)));          // which way is down, seen from the pelvis
    [cmd[0], cmd[1], cmd[2], (cmd[3] - R.h0) * 4, cmd[4]].forEach(put); this.clock().forEach(put);
    for (const i of R.seen) put(q[7 + i] - R.q0[i]); for (const i of R.seen) put(v[6 + i] * .05); this.arm.forEach((a, s) => a.forEach((u, k) => put(u - R.hang[s][k]))); this.a.forEach(put); return f;
  }
  decide() {
    const { R, cmd, ix } = this, o = new Float32Array(3 * this.F); this.hist.forEach((f, i) => o.set(f, i * this.F)); this.a = Float32Array.from(think(this.P, o), v => clip(v, -6, 6)); this.phase = (this.phase + 2 * PI * DT * SUB / R.period) % (2 * PI);
    const sw = .22 * sin(this.phase) * this.moving * clip(cmd[0] / .7, -1, 1); this.arm = this.arm.map((a, s) => a.map((v, k) => { const g = this.armGoal[s] ? this.armGoal[s][k] : this.rest[s][k] + (k ? 0 : s ? -sw : sw), l = R.arm_speed[k] * DT * SUB; return v + clip(g - v, -l, l); }));
    // legs and waist for the asked height and lean, then the leg lift, then the network's part
    const t = R.q0.slice(), c = clip((cmd[3] - .09) / .37, .6, 1.985), sh = Math.min(.62, Math.acos(c / 2)), th = Math.acos(clip(c - cos(sh), -1, 1)), lean = cmd[4] / 2, s0 = sin(PI * (.5 - R.swing)), s = this.clock()[0];
    [['left', s], ['right', -s]].forEach(([n, u]) => { const l = Math.max(0, (u - s0) / (1 - s0)) * R.gait_ff; t[ix[n + '_hip_pitch']] = -th - lean - l; t[ix[n + '_knee']] = th + sh + 2 * l; t[ix[n + '_ankle_pitch']] = -sh - l; }); t[ix.waist_pitch] = lean;
    R.arm.forEach((J, i) => J.forEach((j, k) => t[j] = this.arm[i][k])); R.act.forEach((j, i) => t[j] += this.a[i] * R.act_scale[i]); this.target = t.map((v, i) => clip(v, R.lo[i], R.hi[i]));
    const X = this.d.xmat, b = 9 * this.torso, up = [X[b + 6], X[b + 7], X[b + 8]]; this.hold = new Float64Array(this.n); R.arm.forEach((J, i) => { const q = this.d.qpos, T = this.arms.weigh(i, J.map(j => q[7 + j]), up); J.forEach((j, k) => this.hold[j] = T[k]); });
  }
  /** one 5 ms step; every fourth one starts with a new decision */
  tick() {
    const { R, d, m, mj } = this; if (this.k === 0) this.decide();
    const q = d.qpos, v = d.qvel, c = d.ctrl;
    for (let i = 0; i < this.n; i++) {
      const w = v[6 + i]; let t = this.limp ? -R.kd[i] * .6 * w : R.kp[i] * (this.target[i] - q[7 + i]) - R.kd[i] * w + this.hold[i];
      const lim = R.peak[i] * clip((R.v0[i] - Math.sign(t) * w) / (R.v0[i] - R.v_peak[i]), 0, 1); t = clip(t, -lim, lim);
      this.tau[i] = t; this.heat[i] += DT / 5 * (t * t - this.heat[i]); c[i] = t - R.friction[i] * Math.tanh(w / R.vs[i]);
    }
    mj.mj_step(m, d); this.time += DT; this.k = (this.k + 1) % SUB;
    if (this.k === 0) {
      const l = [9, 9, 9, .25 * DT * SUB, .8 * DT * SUB]; this.cmd = this.cmd.map((v, i) => v + clip(this.want[i] - v, -l[i], l[i])); this.moving = this.cmd[0] || this.cmd[1] || this.cmd[2] ? 1 : 0;
      this.hist = [this.frame(), this.hist[0], this.hist[1]]; if (d.qpos[2] < .36 || d.xmat[9 * this.torso + 8] < .2 || !Number.isFinite(d.qpos[2])) this.fell = true;
    }
  }
  push(vx, vy) { const v = this.d.qvel; v[0] += vx; v[1] += vy; }
  get yaw() { const q = this.d.qpos; return Math.atan2(2 * (q[3] * q[6] + q[4] * q[5]), 1 - 2 * (q[5] ** 2 + q[6] ** 2)); }
  /** forward, left and turning speed of the pelvis, seen from the robot */
  get speed() { const v = this.d.qvel, y = this.yaw, c = cos(y), s = sin(y); return [c * v[0] + s * v[1], -s * v[0] + c * v[1], v[5]]; }
  /** where a hand is in the room */
  hand(s) { const { d } = this, b = this.torso, p = [d.xpos[3 * b], d.xpos[3 * b + 1], d.xpos[3 * b + 2]], X = d.xmat.slice(9 * b, 9 * b + 9), q = d.qpos, t = this.arms.chain(s, this.R.arm[s].map(j => q[7 + j])).tip; return [0, 1, 2].map(i => p[i] + X[3 * i] * t[0] + X[3 * i + 1] * t[1] + X[3 * i + 2] * t[2]); }
  /** Bring a hand to a point in the room; the body squats and leans as far as that needs. Returns how far off the plan is, in metres. */
  reach(s, P) {
    const { R, d } = this, q = d.qpos, y = this.yaw, c = cos(y), n = sin(y), dx = P[0] - q[0], dy = P[1] - q[1], g = [c * dx + n * dy, -n * dx + c * dy, P[2]]; let best = null;
    for (let i = 0; i <= 5; i++) for (let j = 0; j <= 6; j++) {                          // height and lean: the most upright pair that lets the arm get there without stretching
      const h = R.h0 - i * (R.h0 - .56) / 5, l = j * .87 / 6, f = sin(l), k = cos(l), sh = [.298 * f, s ? -.18 : .18, h + .162 + .298 * k], far = Math.hypot(...g.map((v, a) => v - sh[a])), cost = Math.max(0, far - .47) * 30 + Math.max(0, .24 - far) * 12 + (R.h0 - h) * 1.6 + l * .55; if (!best || cost < best.cost) best = { cost, h, l };
    }
    this.want[3] = best.h; this.want[4] = best.l;
    const b = this.torso, X = d.xmat, e = [0, 1, 2].map(i => P[i] - d.xpos[3 * b + i]), t = [0, 1, 2].map(i => X[9 * b + i] * e[0] + X[9 * b + 3 + i] * e[1] + X[9 * b + 6 + i] * e[2]), r = this.arms.reach(s, this.armGoal[s] ?? this.arm[s], t); this.armGoal[s] = r.a; return r.miss;
  }
}
