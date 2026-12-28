# Suit

A knit cover that goes over the robot. Motors, frame, joints and end stops stay as they are. It replaces the look of the separate shells with one continuous surface.

| File | What it is |
|---|---|
| `top.stl`, `*_sleeve.stl`, `*_thigh.stl`, `*_shin.stl` | shape of the seven pieces in mm. The top is drawn with the arms held out by 52 degrees |
| `suit.npz` | the same pieces with skin weights to the robot's links, used in the film |
| `suit_mark.svg` | the print on chest and back |
| `garment.py`, `build.py`, `mark.py` | make these files from the robot's shells |

Cloth area is about 1.06 m2, so roughly 230 g at 220 g/m2.

Not done yet: flat sewing patterns, zips and openings for service, cooling of the motors under the cloth, and a check that cloth cannot be pulled into the elbow, knee and shoulder joints. The film shows the suit; no real one has been sewn.
