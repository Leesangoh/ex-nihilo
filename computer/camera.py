"""Finds bench and dish in the pictures of the two head cameras by printed markers (ArUco, print_markers.py makes the sheets).

Bench: eight markers of 60 mm on the back of the counter. Cup: a paper sleeve with eight markers of 22 mm. Plate: on each face one sticker of 70 mm in the middle and four of 34 mm on the rim; the
draining stand has two of 50 mm beside it, because the raised hand hides the plate: a plate in the stand is where the stand holds it.
Two cameras of 3 megapixels with 105 degree lenses, tilted 42 degrees down. While fingers hide the markers, the dish is taken to stay where it was: on
the bench before the grasp, in the hand after it.
"""
import math, os, sys, threading
import cv2, numpy as np
from brain import Eyes, PDT
D = math.pi / 180; W, HGT, F = 2048, 1536, 790.; K = np.array([[F, 0, W / 2 - .5], [0, F, HGT / 2 - .5], [0, 0, 1]]); DICT = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_100)
TILT = 42 * D; NECK = np.array([0, 0, .388]); CAMS = [np.array([.058, s * .030, .128]) for s in (1, -1)]                    # in the head, from the neck joint
_z = np.array([math.cos(TILT), 0, -math.sin(TILT)]); RC = np.stack([[0, -1, 0], np.cross(_z, [0, -1, 0]), _z], 1)              # columns: right, down, forward in the upper body


def square(c, x, y, s): return np.array([np.asarray(c, float) + a * s / 2 * np.asarray(x, float) + b * s / 2 * np.asarray(y, float) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
def layout():
    """marker number -> (thing, four corners in the frame of the thing), in the order of the detector: top left, top right, bottom right, bottom left"""
    M = {}
    for i in range(8): M[i] = ("bench", square([.34 + .10 * (i % 2), -.42 + .12 * i, .9005], [0, -1, 0], [1, 0, 0], .060))
    for i in range(8): a = i * 45 * D; n = np.array([math.cos(a), math.sin(a), 0]); M[10 + i] = ("cup", square(n * .0405 + [0, 0, .060], np.cross([0, 0, 1], n), [0, 0, 1], .022))
    for i in range(10):
        up = i < 5; k = i % 5; a = (k * 90 + 45) * D; r, s = (0, .070) if k == 4 else (.095, .034); z = (.0236 if up else -.0004) if k == 4 or up else .0144; x = np.array([1., 0, 0]) if up else np.array([-1., 0, 0]); M[20 + i] = ("plate", square([math.cos(a) * r, math.sin(a) * r, z], x, [0, 1, 0], s))
    for i, x in enumerate((-.03, .04)): M[40 + i] = ('stand', square([x, .175, .0006], [0, -1, 0], [1, 0, 0], .050))
    return M


MARKS = layout(); _p = cv2.aruco.DetectorParameters(); _p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX; _p.minMarkerPerimeterRate = .015; _p.adaptiveThreshWinSizeMax = 43; FINDER = cv2.aruco.ArucoDetector(DICT, _p)


def sharpen(img, Q):
    """corners again, finer: along each side of the black square the place where the grey is half way between black and white, a line through these places, crossings of the lines. Q (n, 4, 2)"""
    Q = np.asarray(Q, float); A, B = Q, np.roll(Q, -1, 1); u = B - A; L = np.linalg.norm(u, axis=2, keepdims=True); u = u / L; nrm = np.stack([u[..., 1], -u[..., 0]], -1); mid = Q.mean(1, keepdims=True); nrm *= np.sign((((A + B) / 2 - mid) * nrm).sum(-1))[..., None]
    s = np.linspace(.15, .85, 12); h = np.linspace(-1, 1, 17); r = np.clip(.11 * L[..., 0], 1.6, 4.)                                    # half width of the profile: stays inside the black frame, which is a sixth of the marker
    P = A[:, :, None, None] + (u * L)[:, :, None, None] * s[None, None, :, None, None] + nrm[:, :, None, None] * (h[None, None, None, :] * r[:, :, None, None])[..., None]
    g = cv2.remap(img, P[..., 0].reshape(-1, 17).astype(np.float32), P[..., 1].reshape(-1, 17).astype(np.float32), cv2.INTER_CUBIC).reshape(P.shape[:-1]).astype(float); lo, hi = g[..., :3].mean(-1, keepdims=True), g[..., -3:].mean(-1, keepdims=True); z = g - (lo + hi) / 2
    up = (z[..., :-1] <= 0) & (z[..., 1:] > 0); k = up.argmax(-1); ok = up.any(-1) & ((hi - lo)[..., 0] > 25); z0, z1 = (np.take_along_axis(z, (k + i)[..., None], -1)[..., 0] for i in (0, 1)); off = (h[k] + (h[1] - h[0]) * -z0 / np.where(z1 - z0 == 0, 1, z1 - z0)) * r[:, :, None]; out = Q.copy()
    for n in range(len(Q)):
        if ok[n].sum(1).min() < 6: continue
        lines = []
        for e in range(4): x = s[ok[n, e]] * L[n, e, 0]; y = off[n, e][ok[n, e]]; w = np.abs(y - np.median(y)) < 1.; a, b = np.polyfit(x[w], y[w], 1) if w.sum() > 3 else (0., np.median(y)); lines.append((A[n, e] + nrm[n, e] * b, u[n, e] + nrm[n, e] * a))
        for e in range(4): (p, d), (q, c) = lines[e - 1], lines[e]; out[n, e] = p + d * np.linalg.solve(np.stack([d, -c], 1), q - p)[0]
    return out


def find(img):
    """thing -> (points in its frame, pixels)"""
    c, ids, _ = FINDER.detectMarkers(img); o = {}
    if ids is None: return o
    for q, i in zip(sharpen(img, [x[0] for x in c]), ids.ravel()):
        if int(i) in MARKS: n, p = MARKS[int(i)]; o.setdefault(n, []).append((p, q))
    return {n: (np.concatenate([a for a, _ in v]), np.concatenate([b for _, b in v]).astype(float)) for n, v in o.items()}


def solve(pts, px, cam):
    """pose of the thing in the frame of the upper body (turn, place), and the mean error in pixels"""
    ok, rv, tv, e = cv2.solvePnPGeneric(pts, px, K, None, flags=cv2.SOLVEPNP_SQPNP); best = None
    for r, t in zip(rv, tv):
        r, t = cv2.solvePnPRefineLM(pts, px, K, None, r, t); err = np.sqrt(((cv2.projectPoints(pts, r, t, K, None)[0][:, 0] - px) ** 2).sum(1).mean())
        if best is None or err < best[2]: best = (cv2.Rodrigues(r)[0], t.ravel(), err)
    return RC @ best[0], RC @ best[1] + NECK + CAMS[cam], best[2]


_a = 76.05 * D; IN_STAND = np.array([[1, 0, 0], [0, math.cos(_a), -math.sin(_a)], [0, math.sin(_a), math.cos(_a)]])                   # how a plate leans in the stand


class Camera(Eyes):
    """grab(): two grey pictures taken now. On the robot that is OpenCV, in the simulation a rendered picture"""
    def __init__(self, grab, thing, every=10, threaded=False):
        """threaded: pictures are taken and read by a second thread, because on the robot nothing may hold up the targets for more than 60 ms. The simulation waits for each picture and uses it 60 ms late"""
        self.grab, self.thing, self.every = grab, thing, every; self.n = 0; self.last = None; self.seen = 0; self.asked = 0; self.wait = None; self.b = None; self.epoch = 0; self.memo = []; self.grip = 0; self.counted = -1; self.inhand = False; self.work = self.done = None; self.poses = {}; self.late = 0; self.go = threading.Event() if threaded else None
        if threaded: threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        while True:
            self.go.wait(); self.go.clear(); n = self.work
            try: self.done = (n, self.look())
            except cv2.error as e: self.done = (n, {})

    def fetch(self, brain):
        """the newest finished picture together with the pose the robot had when it was taken, or None"""
        if self.go is None:
            r = None
            if self.wait and self.n - self.wait[0] >= 3: r = self.wait[1:]; self.wait = None
            if self.wait is None and self.n % self.every == 0: self.wait = (self.n, self.look(), self.frames(brain))
            return r
        self.poses[self.n] = self.frames(brain); self.poses.pop(self.n - 100, None); r = None
        if self.done: n, o = self.done; self.done = self.work = None; self.late = self.n - n; r = (o, self.poses[n]) if n in self.poses else None
        if self.work is None: self.work = self.n; self.go.set()
        return r

    def look(self):
        o = {}
        for k, img in enumerate(self.grab()):
            for n, (p, q) in find(img).items():
                R, t, e = solve(p, q, k)
                if e < 1.5: o.setdefault(n, []).append((R, t, len(p)))
        r = {}
        for n, v in o.items(): w = np.array([x[2] for x in v], float); w /= w.sum(); R = sum(a * x[0] for a, x in zip(w, v)); u, _, vt = np.linalg.svd(R); r[n] = (u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt, sum(a * x[1] for a, x in zip(w, v)), max(x[2] for x in v))
        return r

    def frames(self, brain): d, B = brain.B.d, brain.B; return (d.xpos[B.top].copy(), d.xmat[B.top].reshape(3, 3).copy()), (d.xpos[B.wrist].copy(), d.xmat[B.wrist].reshape(3, 3).copy())

    def held(self, brain):
        """the thumb presses for six hundredths of a second: from here on the dish moves with the hand. At that moment, and when it lets go, the place is handed over from one frame to the other"""
        if self.last is None: return False
        if self.n != self.counted:
            self.counted = self.n; press = np.abs(brain.bot.shand_i[17:20]).max() > .25; self.grip = min(self.grip + 1, 6) if press else max(self.grip - 1, 0); now = self.grip >= 3 if not self.inhand else self.grip > 0
            if now != self.inhand:
                self.inhand = now; Wr = self.frames(brain)[1]
                if now: p, a = self.last["world"]; self.last["hand"] = (Wr[1].T @ (p - Wr[0]), Wr[1].T @ a)
                else: p, a = self.last["hand"]; self.last["world"] = (Wr[0] + Wr[1] @ p, Wr[1] @ a)
        return self.inhand

    def tick(self, brain):
        """once per step of 20 ms. A picture is used together with the pose the robot had when it was taken"""
        got = self.fetch(brain)
        if got:
            r, (T, Wr) = got
            if "bench" in r: R, t, _ = r["bench"]; self.b = (R, t, T, self.n)
            self.asked += 1
            if not self.held(brain) and "bench" in r and (self.thing in r or "stand" in r):                   # where the dish is on the bench, remembered for the moment when the raised hand hides it
                Rb, tb, _ = r["bench"]
                if self.thing == "plate" and "stand" in r: R, t, _ = r["stand"]; t = t + R @ np.array([0, .0311, .125]); R = R @ IN_STAND
                elif self.thing in r: R, t, _ = r[self.thing]
                self.memo = (self.memo + [(Rb.T @ (t - tb), Rb.T @ R[:, 2])])[-15:]
            if self.thing == "plate" and "plate" not in r and "stand" in r and not self.held(brain) and not self.seen: R, t, k = r["stand"]; r["plate"] = (R @ IN_STAND, t + R @ np.array([0, .0311, .125]), k); self.seen -= 1
            if self.thing in r:
                R, t, _ = r[self.thing]; p, a = T[0] + T[1] @ t, T[1] @ R[:, 2]; self.seen += 1; new = dict(world=(p, a), hand=(Wr[1].T @ (p - Wr[0]), Wr[1].T @ a)); o = self.last
                self.last = new if o is None else {k: (o[k][0] + .6 * (new[k][0] - o[k][0]), (lambda v: v / np.linalg.norm(v))(o[k][1] + .6 * (new[k][1] - o[k][1]))) if np.linalg.norm(new[k][0] - o[k][0]) < .03 else new[k] for k in new}
        self.n += 1

    def see(self, brain):
        if self.epoch != brain.B.epoch: self.epoch = brain.B.epoch; self.last = self.wait = None            # the robot has just been told where it stands: older sightings are in another frame, except those relative to the bench
        if self.last is None and self.memo: p, a = (np.median([m[i] for m in self.memo], 0) for i in (0, 1)); a /= np.linalg.norm(a); _, Wr = self.frames(brain); self.last = dict(world=(p, a), hand=(Wr[1].T @ (p - Wr[0]), Wr[1].T @ a))
        if self.last is None and self.go is None: self.wait = (self.n - 9, self.look(), self.frames(brain))
        self.tick(brain); T, Wr = self.frames(brain); held = self.held(brain)
        if self.last is None: raise RuntimeError(f"no marker of the {self.thing} in sight")
        if held: p, a = self.last["hand"]; p, a = Wr[0] + Wr[1] @ p, Wr[1] @ a
        else: p, a = self.last["world"]
        return T[1].T @ (p - T[0]), T[1].T @ a

    def pose(self, brain):
        """x, y and direction of the pelvis in the kitchen, from the bench markers seen by the upper body and the joints of the waist"""
        if self.go is None and (self.b is None or self.n - self.b[3] > 50): self.wait = (self.n - 9, self.look(), self.frames(brain))
        self.tick(brain); d, B = brain.B.d, brain.B
        if self.b is None or self.n - self.b[3] > 150: raise RuntimeError("no marker of the bench in sight")
        R, t, T, _ = self.b; Rw = R.T; top = -Rw @ t; P, Rp = d.xpos[1], d.xmat[1].reshape(3, 3); rel = T[1].T @ Rp; pel = Rw @ rel; q = T[1].T @ (P - d.xpos[B.top]); x = top + Rw @ q; return np.array([x[0], x[1], math.atan2(pel[1, 0], pel[0, 0])])


def open_like(c):
    """the size that the sensor gives by itself, newest picture first"""
    c.set(cv2.CAP_PROP_FRAME_WIDTH, 2064); c.set(cv2.CAP_PROP_FRAME_HEIGHT, 1552); c.set(cv2.CAP_PROP_BUFFERSIZE, 1); return c


def real(devices=(0, 2)):
    """the two USB cameras of the head. The lens has to be measured once with a chess board (tools/lens.py); its table straightens the picture here"""
    caps = [cv2.VideoCapture(d) for d in devices]; maps = [np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"lens_{k}.npz")) for k in (0, 1)]
    for c in caps: open_like(c)
    def grab():
        for c in caps: c.grab()
        return [cv2.remap(cv2.cvtColor(c.retrieve()[1], cv2.COLOR_BGR2GRAY), m["x"], m["y"], cv2.INTER_LINEAR) for c, m in zip(caps, maps)]
    return grab
