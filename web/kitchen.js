// A hall of 72 dishwasher kitchens: where they stand, what the robot can bump into, and how they are drawn.
const PI = Math.PI, PITCH = 3.9, SIDE = .65, WIDE = 1.66, BLOCK = 6.68;
export const START = [0, -BLOCK / 2, PI / 2], HALL = [11.2, 12.6];
const STATES = ['closed', 'lower', 'upper'];
const TINTS = [['#f1eee7', '#b98a5c'], ['#8fa598', '#ece7dd'], ['#2f4a5c', '#d9b48a'], ['#c9a27a', '#f0ede6'], ['#a9563c', '#e6ddd0'], ['#4a4d50', '#c79a6b'], ['#d9cdb8', '#3b3d40'], ['#5f7f8c', '#efe9df']];
export const STATIONS = [];
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
for (let k = -2; k < 2; k++) for (const s of [-1, 1]) for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++)
  STATIONS.push({ x: PITCH * (k + .5) + s * SIDE, y: BLOCK * j + WIDE * i, yaw: s < 0 ? 0 : PI, state: STATES[Math.floor(rnd() * 3)], tint: Math.floor(rnd() * TINTS.length), cup: ['#3f7f94', '#d8a23a', '#c4553d', '#e9e6df'][Math.floor(rnd() * 4)] });

/** simple fixed boxes the robot collides with, added to the robot's own MuJoCo model */
export function withKitchens(xml) {
  const solid = (x, y, yaw, [x0, y0, z0, x1, y1, z1]) => { const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, c = Math.cos(yaw), s = Math.sin(yaw); return `<geom type="box" contype="1" conaffinity="0" friction="0.5" pos="${(x + c * cx - s * cy).toFixed(4)} ${(y + s * cx + c * cy).toFixed(4)} ${((z0 + z1) / 2).toFixed(4)}" size="${((x1 - x0) / 2).toFixed(4)} ${((y1 - y0) / 2).toFixed(4)} ${((z1 - z0) / 2).toFixed(4)}"/>`; };
  const g = [];
  for (const { x, y, yaw, state } of STATIONS) {
    g.push(solid(x, y, yaw, [-.02, -.82, 0, .63, .82, .9]));
    if (state !== 'closed') g.push(solid(x, y, yaw, [-.72, -.656, .1, 0, -.064, .165]));
    if (state === 'lower') g.push(solid(x, y, yaw, [-.40, -.625, .18, 0, -.095, .31]));
    if (state === 'upper') g.push(solid(x, y, yaw, [-.35, -.625, .51, 0, -.095, .61]));
  }
  const [X, Y] = HALL; for (const b of [[-X - .2, -Y, 0, -X, Y, 3], [X, -Y, 0, X + .2, Y, 3], [-X, -Y - .2, 0, X, -Y, 3], [-X, Y, 0, X, Y + .2, 3]]) g.push(solid(0, 0, 0, b));
  return xml.replace('</worldbody>', g.join('\n') + '</worldbody>').replace('<size memory="2M"/>', '<size memory="6M"/>');
}

export function drawKitchens(T, { mergeGeometries }, { RoundedBoxGeometry }, data) {
  const root = new T.Group(), M = new T.Matrix4(), Q = new T.Quaternion(), P = new T.Vector3(), ONE = new T.Vector3(1, 1, 1), KIND = { rack: 'steel', glaze: 'ceramic' };
  const at = (g, p, q) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); return g.applyMatrix4(M.compose(P.set(...p), Q.set(q[1], q[2], q[3], q[0]), ONE)); };
  const turn = pts => new T.LatheGeometry(pts.map(([x, y]) => new T.Vector2(x, y)), 26).rotateX(PI / 2);
  const DISH = { plate: () => turn([[0, 0], [.066, 0], [.07, .004], [.114, .017], [.12, .021], [.117, .0235], [.108, .02], [.074, .009], [0, .007]]), cup: () => turn([[0, 0], [.031, 0], [.036, .006], [.04, .09], [.0385, .095], [.036, .092], [.0325, .01], [0, .008]]), bowl: () => turn([[0, 0], [.036, 0], [.04, .006], [.062, .03], [.075, .058], [.073, .061], [.07, .057], [.056, .03], [.034, .01], [0, .008]]) };
  const shapes = {};
  for (const st of STATES) shapes[st] = [false, true].map(far => {
    const by = {};
    for (const [type, mat, z, p, q] of data[st].shapes) {
      if (far && type === 3 && z[0] < .005) continue; let g;
      if (type === 6) { const big = Math.max(...z) > .2 && Math.min(...z) > .009; g = big && !far ? new RoundedBoxGeometry(2 * z[0], 2 * z[1], 2 * z[2], 2, .004) : new T.BoxGeometry(2 * z[0], 2 * z[1], 2 * z[2]); }
      else { const n = z[0] > .015 ? 24 : z[0] > .005 ? 12 : 5; g = new T.CylinderGeometry(z[0], z[0], 2 * z[1], n, 1, z[0] < .005).rotateX(PI / 2); }
      (by[KIND[mat] ?? mat] ??= []).push(at(g, p, q));
    }
    for (const [kind, p, q] of data[st].dishes) (by[kind === 'plate' ? 'ceramic' : kind] ??= []).push(at(DISH[kind](), p, q));
    return Object.fromEntries(Object.entries(by).map(([k, v]) => [k, mergeGeometries(v)]));
  });
  const std = (color, roughness, metalness = 0, more = {}) => new T.MeshStandardMaterial({ color, roughness, metalness, side: T.DoubleSide, ...more });
  const same = { steel: std('#c3c8cb', .28, .9), dark: std('#1d1f22', .6), ceramic: std('#f6f3ec', .22), bowl: std('#c97f4e', .3) }, cups = {};
  const tints = TINTS.map(([a, b]) => ({ panel: std(a, .5), door: std(a, .42), wood: std(b, .5) }));
  for (const s of STATIONS) {
    const lod = new T.LOD(); shapes[s.state].forEach((by, i) => {
      const g = new T.Group(); for (const [k, geo] of Object.entries(by)) { const m = new T.Mesh(geo, k === 'cup' ? cups[s.cup] ??= std(s.cup, .3) : tints[s.tint][k] ?? same[k]); m.castShadow = !i; m.receiveShadow = true; g.add(m); } lod.addLevel(g, i ? 7.5 : 0);
    });
    lod.position.set(s.x, s.y, 0); lod.rotation.z = s.yaw; root.add(lod);
  }
  // hall: walls, long lights over the aisles
  const [X, Y] = HALL, wall = std('#6d8a8e', .9), glow = new T.MeshBasicMaterial({ color: '#fff3df', fog: false });
  for (const [w, d, x, y] of [[.2, 2 * Y, -X - .1, 0], [.2, 2 * Y, X + .1, 0], [2 * X, .2, 0, -Y - .1], [2 * X, .2, 0, Y + .1]]) { const m = new T.Mesh(new T.BoxGeometry(w, d, 4.6), wall); m.position.set(x, y, 2.3); root.add(m); }
  for (let k = -2; k < 3; k++) for (let j = -1; j < 2; j++) { const m = new T.Mesh(new T.BoxGeometry(.12, 5, .05), glow); m.position.set(k * PITCH, j * BLOCK, 4.2); root.add(m); }
  return root;
}

/** is this spot on the floor taken by a kitchen, an open door or a wall? */
export function taken(x, y) {
  if (Math.abs(x) > HALL[0] || Math.abs(y) > HALL[1]) return true;
  for (const s of STATIONS) { const c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = x - s.x, dy = y - s.y, u = c * dx + n * dy, v = -n * dx + c * dy; if (u > -.04 && u < .65 && Math.abs(v) < .84 || s.state !== 'closed' && u > -.76 && u <= 0 && v > -.70 && v < -.02) return true; }
  return false;
}
