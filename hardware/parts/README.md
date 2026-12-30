# One 3D file and one drawing for every part that has to be made

Folder = assembly, file = part. `index.csv` has the material, the way of making, the number of pieces for one robot, the size and the volume. `fits.csv` lists every seat with its fit and limits, and what sits in it.

| Folder | What | For one robot |
|---|---|---|
| `robot` | bones, links, covers, hands without their motors | 1 |
| `motor_L`, `motor_F`, `motor_M`, `motor_S`, `motor_XS`, `motor_W` | the six sizes of joint motors | 2, 3, 11, 7, 3, 4 |
| `finger_motor`, `palm_motor` | the motors of the hands | 22, 10 |
| `hand` | parts of the hand that are not in `robot` | 2 |

## How to read a drawing

- It is a **draft made by a program. Nobody checked it.** The line "Checked by" is empty on purpose: a mechanical engineer has to go through each sheet and sign it before a shop starts.
- The shape comes from the STEP file. The sheet has what a STEP file cannot say: fits, threads, tolerances, material, heat treatment, surface, number of pieces.
- Fits are set by rule from the kind of the part that sits there: H7 for dowels, crossed roller bearings and stators, H6 for ball bearings, R6 or N6 for drawn cup needle bearings, G6 for bores that are the race of a needle cage, h5 and js5 for shafts, and so on. The rules are in `tools/fab/mates.py`. An engineer may well choose others for heat, for thin walls or for a printed metal.
- The limits count from the size in the drawing. Some bores are drawn with their play already in them, 4.04 for a pin of 4, for example.
- "Mirrored" means that the robot also needs the part as seen in a mirror. Mirror the STEP file.
- Parts of printed metal get 0.5 mm of stock on every seat, thread and motor face, and are machined after stress relief.
- Balls and their seats in the rods are lapped in pairs.

Make one motor M and one ankle first. Change the drawings with what you learn, then order the rest.

These files are made by `tools/fab`: `exp.py`, `mates.py`, `draw.py`, `orders.py`, `publish.py`. `python3 tools/complete_check.py` says if a drawing is older than its part.
