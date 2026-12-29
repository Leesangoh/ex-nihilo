# All 30 strength tests

Calculated on the drawn parts, nothing measured. The factor is yield strength divided by the highest stress that the solver counts. It leaves out the rims of bolts and loads and sharp inner corners, where a linear calculation gives no usable number. To show what that hides, the last two columns look at every point of the surface more than 2 mm away from a bolt or load.

| Test | Target | Factor | Points above yield | Highest stress / yield |
|---|---|---|---|---|
| `ank_bell_p_158` | 1.5 | 1.72 | 0 of 22,018 | 0.47 |
| `ank_crank_p_158` | 1.5 | 1.69 | 0 of 41,256 | 0.79 |
| `ank_link_p_158` | 1.5 | 1.53 | 3 of 32,054 | 1.03 |
| `ank_rod_p_7000` | 1.5 | 1.57 | 0 of 71,947 | 0.64 |
| `ank_rod_r_48` | 1.5 | 1.53 | 0 of 19,113 | 0.32 |
| `ankle_post_pitch` | 1.5 | 2.14 | 0 of 28,017 | 0.47 |
| `ankle_post_roll` | 1.5 | 2.01 | 0 of 34,592 | 0.65 |
| `arm_plate_158` | 1.3 | 4.76 | 0 of 52,084 | 0.14 |
| `chest_arm_158` | 1.5 | 4.60 | 0 of 208,139 | 0.85 |
| `chest_waist_516` | 1.5 | 1.61 | 6 of 194,039 | 1.80 |
| `elbow_crank_158` | 1.3 | 1.69 | 0 of 40,207 | 0.67 |
| `elbow_lever_158` | 1.3 | 1.37 | 0 of 39,198 | 0.69 |
| `elbow_rod_158` | 1.3 | 1.65 | 0 of 14,997 | 0.61 |
| `foot_frame_158` | 1.5 | 1.72 | 0 of 13,626 | 0.61 |
| `hip_cup_210` | 1.3 | 3.02 | 1 of 65,626 | 1.12 |
| `hip_link_pitch` | 1.3 | 1.47 | 1 of 84,340 | 1.26 |
| `hip_link_roll` | 1.3 | 1.73 | 4 of 76,186 | 1.51 |
| `hip_ring_stop` | 1.5 | 1.62 | 0 of 24,138 | 0.62 |
| `hip_tube_210` | 1.3 | 2.38 | 0 of 76,950 | 0.56 |
| `knee_crank_300` | 1.3 | 1.34 | 0 of 38,594 | 0.67 |
| `knee_lever_300` | 1.3 | 1.51 | 0 of 27,444 | 0.66 |
| `knee_rod_300` | 1.3 | 1.41 | 0 of 6,252 | 0.91 |
| `shoulder_ball_158` | 1.3 | 2.68 | 0 of 79,014 | 0.52 |
| `waist_crank_516` | 1.3 | 1.40 | 0 of 24,109 | 0.71 |
| `waist_crank_stop` | 1.3 | 1.64 | 0 of 24,009 | 0.84 |
| `waist_cross_516` | 1.3 | 1.41 | 0 of 81,374 | 0.79 |
| `waist_rod_516` | 1.5 | 2.06 | 0 of 5,711 | 0.43 |
| `wr_carrier_max` | 1.5 | 2.12 | 0 of 64,702 | 0.97 |
| `wr_piston_low` | 1.5 | 73.37 | 0 of 11,551 | 0.01 |
| `wr_rod_pull` | 1.5 | 3.07 | 0 of 36,224 | 0.27 |

All 30 reach their target. 25 have no point above yield. The other 5 have a few: 3 in `ank_link_p_158`, 6 in `chest_waist_516`, 1 in `hip_cup_210`, 1 in `hip_link_pitch`, 4 in `hip_link_roll`. Under a single load such a spot yields a little and passes the load on. Under many thousand steps it is where a crack starts. The spot in the chest sits at the foot of the waist stop. Rounding it was tried and could not be tested, because the solver gives only a rough answer for a part with so much detail.

The short ankle link, its crank and the bell crank were cut back so that they no longer touch at the ends of the travel, and tested again after that.

The chest and lifting tests are rough, because the part has very fine detail. `wr_piston_low` gave 7.2 in one run and 73 in the next with the same load of 110 N. We do not know why. Both are far above the target.

Two more tests are in `hardware/robot/source`: one lifting eye carries the whole robot at 30 degrees with a factor of 5.99 (target 5), and the bar that holds the battery at 50 g forward has 2.58 (target 1.5).

Fatigue, falls and impact are in none of these numbers.

Table made with `media/strength_table.py`.
