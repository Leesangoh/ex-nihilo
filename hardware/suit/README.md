# Suit

A knit cover that goes over the robot. Motors, frame, joints and end stops stay as they are. It replaces the look of the separate shells with one continuous surface.

| File | What it is |
|---|---|
| `top.stl`, `*_sleeve.stl`, `*_thigh.stl`, `*_shin.stl` | shape of the seven pieces in mm. The top is drawn with the arms held out by 52 degrees |
| `suit.npz` | the same pieces with skin weights to the robot's links, used in the film |
| `patterns/patterns.pdf`, `patterns/*.dxf` | 14 flat pieces in full size, with 10 mm seam allowance, openings and marks every 50 mm |
| `patterns/pieces.csv` | size, cloth, seam length and stretch of each piece |
| `chest.stl`, `patterns.py` | the back of the chest as it is now, and the program that lays the pieces flat |
| `suit_mark.svg` | the print on chest and back |
| `garment.py`, `build.py`, `mark.py` | make these files from the robot's shells |

Cloth area is about 1.07 m2 with seam allowance, so roughly 235 g at 220 g/m2. Buy 2 m2.

## Sewing

Cloth: black knit that stretches 40 % or more both ways, about 220 g/m2, with a fire class that suits the lab (ask for FMVSS 302 or DIN 4102 B1). The pieces are already 5 % narrower and 2 % shorter than the robot, so the suit sits tight.

1. Print `patterns.pdf` at 100 % on a plotter, measure the 100 mm line, or cut from the DXF files (red: cut, blue: seam, green: openings).
2. Bind the edges of the two windows in the back with elastic tape. The large one leaves the back lid, the air holes and the stop button free. **Never cover the stop button or the air holes.**
3. Top: sew front to back along the right shoulder, right arm and right side, mark on mark. On the left side sew in a separating zip from the hem up under the arm to the end of the sleeve, and hook and loop tape along the shoulder. The top then opens like a coat and goes on without taking the arms off. Leave a slit of 30 mm in both shoulder seams, 78 mm from the middle, for the lifting eyes.
4. Sleeves, thighs, shins: sew one side, put hook and loop tape on the other.
5. Sew elastic with silicone dots into every hem.

## What is not known

The flat pieces stretch by up to 15 % at the shoulders and up to 11 % on the legs when they are put on. A knit takes that, but wrinkles may show. No piece has been sewn. The motors get warmer under cloth: measure them with and without the suit before the robot works in it. Nobody has checked that no fold can be pulled into elbow, knee or shoulder, so keep hands away and look for it in the first slow moves.
