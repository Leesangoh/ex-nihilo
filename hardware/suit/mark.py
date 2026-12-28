"""print on the suit: an own mark (a joint seen from its axis: open ring with a hub), the name below, a small mark on the back, darker side panels. channels: R front, G back, B side panels"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, sys
NAME = sys.argv[1] if len(sys.argv) > 1 else 'DH-01'; W, H, Q = .30, .40, 14000; w, h = int(W * Q), int(H * Q); X = lambda y: (y / W + .5) * w; Y = lambda z: h - (z - 1.05) / H * h
def ring(d, y, z, D, s, dot):
    b = [X(y - D / 2), Y(z + D / 2), X(y + D / 2), Y(z - D / 2)]
    for a in (-32, 148): d.arc(b, a, a + 154, fill=255, width=int(s * Q))
    r = dot / 2; d.ellipse([X(y - r), Y(z + r), X(y + r), Y(z - r)], fill=255)
def word(d, t, y, z, cap, sp=.16):
    f = ImageFont.truetype('InterDisplay-Medium.otf', int(cap / .727 * Q)); L = [f.getlength(c) for c in t]; g = sp * cap * Q; tot = sum(L) + g * (len(t) - 1); x = X(y) - tot / 2
    for c, l in zip(t, L): d.text((x, Y(z)), c, font=f, fill=255, anchor='ls'); x += l + g
C = []
for back in (0, 1):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    if not back: ring(d, 0, 1.262, .062, .0095, .017); word(d, NAME, 0, 1.196, .0095)
    else: ring(d, 0, 1.325, .040, .0062, .011)
    C.append(im.transpose(Image.FLIP_LEFT_RIGHT) if back else im)
im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); z = np.linspace(1.05, 1.225, 60); e = .083 + .052 * ((z - 1.05) / .175) ** 1.6
for s in (1, -1): d.polygon([(X(s * a), Y(b)) for a, b in zip(e, z)] + [(X(s * .15), Y(1.225)), (X(s * .15), Y(1.05))], fill=255)
C.append(im); I = Image.merge('RGB', C).resize((w // 2, h // 2), Image.LANCZOS); I.save('suit_mark.png'); I.resize((w // 8, h // 8)).save('mk.png'); print(I.size)
