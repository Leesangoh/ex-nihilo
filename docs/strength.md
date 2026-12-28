# All 30 strength tests

Calculated on the drawn parts, nothing measured. The factor is yield strength divided by the highest stress that the solver counts. It leaves out the rims of bolts and loads and sharp inner corners, where a linear calculation gives no usable number. To show what that hides, the last two columns look at every point of the surface more than 2 mm away from a bolt or load.

| Test | Target | Factor | Points above yield | Highest stress / yield |
|---|---|---|---|---|
| `ank_bell_p_158` | 1.5 | 1.72 | 0 of 22,443 | 0.47 |
| `ank_crank_p_158` | 1.5 | 1.68 | 11 of 27,089 | 1.98 |
| `ank_link_p_158` | 1.5 | 1.52 | 118 of 32,866 | 3.61 |
| `ank_rod_p_7000` | 1.5 | 1.61 | 45 of 36,876 | 1.58 |
| `ank_rod_r_48` | 1.5 | 1.53 | 0 of 19,113 | 0.32 |
| `ankle_post_pitch` | 1.5 | 2.14 | 34 of 32,588 | 1.82 |
| `ankle_post_roll` | 1.5 | 2.35 | 20 of 42,498 | 1.07 |
| `arm_plate_158` | 1.3 | 4.76 | 0 of 52,084 | 0.14 |
| `chest_arm_158` | 1.5 | 4.55 | 0 of 208,114 | 0.75 |
| `chest_waist_516` | 1.5 | 1.62 | 8 of 197,094 | 1.92 |
| `elbow_crank_158` | 1.3 | 1.69 | 0 of 40,207 | 0.67 |
| `elbow_lever_158` | 1.3 | 1.31 | 17 of 39,298 | 1.23 |
| `elbow_rod_158` | 1.3 | 1.39 | 2 of 6,296 | 1.01 |
| `foot_frame_158` | 1.5 | 1.72 | 0 of 13,626 | 0.61 |
| `hip_cup_210` | 1.3 | 3.02 | 1 of 65,212 | 1.09 |
| `hip_link_pitch` | 1.3 | 1.51 | 40 of 81,986 | 3.34 |
| `hip_link_roll` | 1.3 | 1.70 | 31 of 79,505 | 3.20 |
| `hip_ring_stop` | 1.5 | 1.71 | 14 of 34,092 | 2.62 |
| `hip_tube_210` | 1.3 | 2.38 | 0 of 76,950 | 0.56 |
| `knee_crank_300` | 1.3 | 1.35 | 2 of 38,758 | 1.03 |
| `knee_lever_300` | 1.3 | 1.51 | 0 of 27,444 | 0.66 |
| `knee_rod_300` | 1.3 | 1.41 | 0 of 6,252 | 0.91 |
| `shoulder_ball_158` | 1.3 | 2.68 | 0 of 79,014 | 0.52 |
| `waist_crank_516` | 1.3 | 1.49 | 7 of 27,810 | 1.09 |
| `waist_crank_stop` | 1.3 | 3.49 | 24 of 21,309 | 2.48 |
| `waist_cross_516` | 1.3 | 1.41 | 0 of 81,374 | 0.79 |
| `waist_rod_516` | 1.5 | 2.06 | 0 of 5,711 | 0.43 |
| `wr_carrier_max` | 1.5 | 1.77 | 8 of 72,082 | 1.73 |
| `wr_piston_low` | 1.5 | 73.37 | 0 of 11,551 | 0.01 |
| `wr_rod_pull` | 1.5 | 3.07 | 0 of 36,224 | 0.27 |

All 30 reach their target. 14 have no point above yield. In the other 16, small spots at sharp corners are above it, most of all in `ank_link_p_158`, `ank_rod_p_7000`, `hip_link_pitch`, `ankle_post_pitch` and `hip_link_roll`. Under a single load such a spot yields a little and passes the load on. Under many thousand steps it is where a crack starts. These corners need a radius before anyone makes the parts.

The chest and lifting tests are rough, because the part has very fine detail. `wr_piston_low` gave 7.2 in one run and 73 in the next with the same load of 110 N. We do not know why. Both are far above the target.

Two more tests are in `hardware/robot/source`: one lifting eye carries the whole robot at 30 degrees with a factor of 5.99 (target 5), and the bar that holds the battery at 50 g forward has 2.58 (target 1.5).

Fatigue, falls and impact are in none of these numbers.

Table made with `media/strength_table.py`.
