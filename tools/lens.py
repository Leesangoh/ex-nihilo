#!/usr/bin/env python3
"""Measures the lens of a head camera with a chess board of 9 x 6 inner corners, 25 mm squares, glued on a flat plate.

    python tools/lens.py 0 0        camera 0 (left eye), device /dev/video0
    python tools/lens.py 1 2        camera 1 (right eye), device /dev/video2

Move the board slowly through the whole picture, also into the corners and tilted. 40 pictures are taken by themselves. Writes computer/lens_N.npz, which camera.py uses.
"""
import os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "computer"))
import camera as C
N, S = (9, 6), .025; OBJ = np.zeros((54, 1, 3), np.float32); OBJ[:, 0, :2] = np.mgrid[:9, :6].T.reshape(-1, 2) * S


def flag(n): return getattr(cv2.fisheye, n, None) or getattr(cv2, n)                                # OpenCV 4 and 5 keep them in different places


def solve(views, size):
    """views: corner lists. Returns the two tables that make a picture as the ideal lens of camera.py would, and the mean error in pixels"""
    K, d = np.eye(3), np.zeros((4, 1)); e, K, d, _, _ = cv2.fisheye.calibrate([OBJ.reshape(1, -1, 3).astype(float)] * len(views), [np.reshape(v, (1, -1, 2)).astype(float) for v in views], size, K, d, flags=flag("CALIB_RECOMPUTE_EXTRINSIC") | flag("CALIB_FIX_SKEW"))
    x, y = cv2.fisheye.initUndistortRectifyMap(K, d, np.eye(3), C.K, (C.W, C.HGT), cv2.CV_32FC1); return x, y, e


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    k, dev = map(int, sys.argv[1:3]); cap = C.open_like(cv2.VideoCapture(dev)); V = []
    while len(V) < 40:
        ok, f = cap.read(); assert ok, "no picture"; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); ok, c = cv2.findChessboardCorners(g, N, flags=cv2.CALIB_CB_ADAPTIVE_THRESH | cv2.CALIB_CB_FAST_CHECK)
        if not ok: continue
        c = cv2.cornerSubPix(g, c, (5, 5), (-1, -1), (3, 30, .01)).reshape(-1, 1, 2)
        if all(np.abs(c - v).mean() > 40 for v in V): V.append(c); print(f"{len(V)} of 40")
    x, y, e = solve(V, g.shape[::-1]); print(f"mean error {e:.2f} pixels" + ("" if e < .6 else ": too much, flat board? sharp picture? Once more")); np.savez_compressed(os.path.join(os.path.dirname(C.__file__), f"lens_{k}.npz"), x=x, y=y)
