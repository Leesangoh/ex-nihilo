# Gears

Order data for all 38 gears of the robot, 571 pieces: [gears.csv](gears.csv). The tooth shape is in the STEP file of the part in [hardware/parts](../parts/README.md), the rest is here.

| Column | Meaning |
|---|---|
| span over teeth, span mm | length over that many teeth, with its tolerance, for outside gears |
| pin mm, over or between pins mm | size over two pins for outside gears, between two pins for ring gears |
| quality ISO 1328-1 | 5 for ground gears of the motors, 7 for the thumb |
| lead relief at the driven end | how much the flank is ground back at the end where the shaft twists away. It spreads the load again over the whole width |

All are straight teeth, 20 degrees. The centre distances of sun and planet and of ring and planet agree in every stage, and the planets can be put in at even angles. Checked by `tools/fab/gear_data.py`, which also compares its formula with a table value.

Ask a gear maker for: his opinion on the lead relief, the depth of case hardening for modules of 0.5 mm and less, the grinding of teeth this small, and a noise test of the first pair. The bevel gears of the thumb are measured with their partner.
