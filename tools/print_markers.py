#!/usr/bin/env python3
"""Makes markers.pdf, the sheets to print at 100 % on matt paper (A4). Measure one black square afterwards: 60.0 mm for the bench.   pip install opencv-python reportlab"""
import os, sys
import cv2, numpy as np
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "computer"))
import camera as C
out = sys.argv[1] if len(sys.argv) > 1 else "markers.pdf"; p = canvas.Canvas(out, pagesize=(210 * mm, 297 * mm)); T = dict(bench="Bench: rows as in docs/assembly_manual.md, the arrow points away from the robot", cup="Cup: cut the strip, wrap it round a cup of 81 mm, middle 60 mm over the bottom", plate="Plate: 20 to 24 on the eating side, 25 to 29 on the back, 24 and 29 in the middle", stand="Draining stand: on the counter to its left, 175 mm from its middle")
for thing, title in T.items():
    ids = [i for i, (n, _) in C.MARKS.items() if n == thing]; x, y, row = 15., 262., 0.; p.setFont("Helvetica", 11); p.drawString(15 * mm, 280 * mm, title)
    for i in ids:
        s = 1000 * float(np.linalg.norm(C.MARKS[i][1][1] - C.MARKS[i][1][0])); q = s * 4 / 3; gap = 14 if thing != "cup" else 31.8 - q
        if x + q > 198: x = 15.; y -= row + 14; row = 0
        if y - q < 12: p.showPage(); p.setFont("Helvetica", 11); p.drawString(15 * mm, 280 * mm, title); x, y, row = 15., 262., 0.
        img = np.full((320, 320), 255, np.uint8); img[40:280, 40:280] = cv2.aruco.generateImageMarker(C.DICT, i, 240); p.drawImage(ImageReader(Image.fromarray(cv2.resize(img, (960, 960), interpolation=cv2.INTER_NEAREST))), x * mm, (y - q) * mm, q * mm, q * mm); p.setLineWidth(.2); p.setStrokeGray(.7); p.rect(x * mm, (y - q) * mm, q * mm, q * mm)
        p.setFont("Helvetica", 7); p.setFillGray(.4); p.drawString((x + 1) * mm, (y - q - 3) * mm, f"{i}, {s:.0f} mm, up ^"); p.setFillGray(0); x += q + gap; row = max(row, q)
    p.showPage()
p.save(); print(out)
