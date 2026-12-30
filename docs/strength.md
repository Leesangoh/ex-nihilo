# Strength tests

Calculated on the drawn parts, nothing measured. The factor is yield strength divided by the highest stress that the solver counts. It leaves out the rims of bolts and loads and sharp inner corners, where a linear calculation gives no usable number. To show what that hides, the last two columns look at every point of the surface more than 2 mm away from a bolt or load.

| Test | Target | Factor | Points above yield | Highest stress / yield |
|---|---|---|---|---|
| `ank_bell_p_158` | 1.5 | 1.72 | 0 of 22,018 | 0.47 |
| `ank_crank_p_158` | 1.5 | 1.69 | 0 of 41,256 | 0.79 |
| `ank_link_p_158` | 1.5 | 1.54 | 11 of 30,517 | 1.10 |
| `ank_rod_p_7000` | 1.5 | 1.57 | 0 of 71,947 | 0.64 |
| `ank_rod_r_48` | 1.5 | 1.53 | 0 of 19,113 | 0.32 |
| `arm_plate_158` | 1.3 | 4.76 | 0 of 52,084 | 0.14 |
| `elbow_crank_158` | 1.3 | 1.69 | 0 of 40,207 | 0.67 |
| `elbow_lever_158` | 1.3 | 1.37 | 0 of 39,198 | 0.69 |
| `elbow_rod_158` | 1.3 | 1.65 | 0 of 14,997 | 0.61 |
| `foot_frame_158` | 1.5 | 1.72 | 0 of 13,626 | 0.61 |
| `hip_cup_210` | 1.3 | 3.05 | 0 of 72,219 | 0.71 |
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
| `waist_rod_516` | 1.5 | 2.06 | 0 of 5,711 | 0.43 |
| `wr_carrier_max` | 1.5 | 2.12 | 0 of 64,702 | 0.97 |
| `wr_piston_low` | 1.5 | 73.37 | 0 of 11,551 | 0.01 |
| `wr_rod_pull` | 1.5 | 3.07 | 0 of 36,224 | 0.27 |

All 25 in this table reach their target. 22 have no point above yield. The other 3 have a few: 11 in `ank_link_p_158`, 1 in `hip_link_pitch`, 4 in `hip_link_roll`. In the ankle link a step of 0.2 mm beside the ball had reached 2.7 times the yield strength. It is gone, and so are the square corners of the slot for the ball. What is left lies at the end of a rounding and is 10 % above. The spots of `hip_link` lie on the rim of one screw hole, under the head of the screw. The head clamps that place, which the calculation leaves out. The slot in `hip_cup` got round corners. Under a single load such a spot yields a little and passes the load on. Under many thousand steps it is where a crack starts. The spot in the chest sits at the foot of the waist stop. Rounding it was tried and could not be tested, because the solver gives only a rough answer for a part with so much detail.

The short ankle link, its crank and the bell crank were cut back so that they no longer touch at the ends of the travel, and tested again after that.

The chest and lifting tests are rough, because the part has very fine detail. `wr_piston_low` gave 7.2 in one run and 73 in the next with the same load of 110 N. We do not know why. Both are far above the target.

Two more tests are in `hardware/robot/source`: one lifting eye carries 71 kg at 30 degrees with a factor of 6.57 (target 5), so 5.9 at today's 79 kg, and the bar that holds the battery at 50 g forward has 2.58 (target 1.5).

## Limbs and changed parts, 30 December 2026

The thighs, shins and arms were not in the first list. When they were tested at last, the shin failed with a factor of 0.15 to 0.8. It was drawn again: titanium in place of aluminium, 3 to 4 mm wider at the calf, windows for the assembly on the inner side and the back, and a metal lid at the back that carries load. The figures of the shin count shin and lid as one piece, with the screw heads of the lid left out.

A second round on the shin found more. The wall beside the axle of the roll bell crank was cut away to nothing by an assembly window. A motor screw had 0.9 mm of metal in front of it. Seven slivers of 0.02 to 0.6 mm buckled first. Six of the sixteen lid screws had no metal for their threads, which the one piece test cannot show. All of this is changed in the drawing: a smaller window, a wider motor plate, blocks for the threads, no slivers. `tools/screw_check.py` now looks at the thread of every one of the 635 screws. Apart from those six per leg it found none without grip.

| Test | Load | Target | Factor |
|---|---|---|---|
| `thigh_knee_300` | knee motor at 300 Nm | 1.5 | 2.01 |
| `thigh_knee_back` | the same, backwards | 1.5 | 2.66 |
| `thigh_side_210` | 210 Nm sideways at the hip | 1.5 | 2.55 |
| `shin_ankle_158` | ankle motor at 158 Nm | 1.5 | 2.16 |
| `shin_ankle_back` | the same, backwards | 1.5 | 1.84 |
| `shin_knee_300` | knee at 300 Nm | 1.5 | 4.15 |
| `shin_side_210` | 210 Nm sideways at the hip | 1.5 | 3.62 |
| `shin_roll_48` | ankle sideways at 48 Nm | 1.5 | 4.33 |
| `upper_arm_158` | elbow at 158 Nm | 1.5 | 2.67 |
| `upper_arm_back` | the same, backwards | 1.5 | 2.06 |
| `upper_arm_side` | 80 Nm sideways | 1.5 | 9.14 |
| `forearm_158` | elbow at 158 Nm | 1.5 | 5.56 |
| `forearm_side` | 80 Nm sideways | 1.5 | 12.6 |
| `chest_waist_516` | waist at 516 Nm | 1.5 | 1.71 |
| `chest_arm_158` | arm at 158 Nm, two ways at once | 1.5 | 5.54 |
| `waist_cross_pins` | waist at 516 Nm, separate pins | 1.3 | 1.39 |
| `ankle_post_pitch2` | ankle at 158 Nm | 1.5 | 2.13 |
| `ankle_post_roll2` | ankle sideways at 48 Nm | 1.5 | 2.00 |
| `post_ear_3800` | rear ear of the ankle post, 3.8 kN | 1.5 | 8.58 |
| `post_ear_side` | the same ear, 1.5 kN sideways and down | 1.5 | 4.42 |
| `thumb_post_side` | thumb pushed sideways, 11 N | 2 | 3.21 |

By hand: each M3 screw of the calf lid carries up to 194 N along the joint. Friction alone holds about 495 N at 3.3 kN of screw tension. A waist pin carries 20.1 kN and is stressed to about 260 MPa in bending, with a yield strength of 1600 MPa.

The long rod of ankle pitch is bent and gets pushed when the robot stands on its toes, so it was also calculated as a bent rod under 7 kN with its true section every 1.5 mm (`limb_tests/bent_rod.py`): it buckles at 18.4 kN, a factor of 2.62, and the stress with the growing bow is 580 MPa, a factor of 1.86. With the toes fully down (40 degrees) it stays 0.28 mm clear of the shin. Two degrees further it touches, so this limit must not be widened.

The solver calls the shin, chest and arm figures rough, because the parts have very fine detail. Load cases: `hardware/robot/source/limb_tests`.

The chest figures are those of the deeper chest for the computer board. Two flaws came up on the way and were drawn out: the room inside broke through the roof beside the neck (factor 1.42), and a thin lip behind the back lid buckled first (1.32).

The knee motor after the change to the bearing 80 x 96 x 8, all at 300 Nm: output carrier 5.02 (target 2), end stop 1.63 (target 1.5), pins of the ring gear 7.11 (target 2), gear tooth 2.26 (target 1.5). Files: `hardware/motor_L/source`.


## Gear teeth of the joint motors

The sun gears are thin and long and are turned in at one end. Under load they twist, and the teeth near that end take most of the force. As first drawn, stage 2 of M and S and both stages of XS would not have stood their peak torque: 2,700 to 3,500 MPa of contact stress, where case-hardened teeth stand 2,400 MPa for a short life and 1,500 MPa for ever. The cure is a normal step of gear grinding: the flank of the sun is ground back by a few um at the driven end, so that it fits when twisted. The drawings and parts lists ask for it now.

| Gear | Peak Nm | Load factor, plain | Contact MPa, plain | Relief um | Load factor, ground | Contact MPa, ground | Bending MPa, ground | Load peaks it stands |
|---|---|---|---|---|---|---|---|---|
| L stage 1 | 300 | 1.96 | 1,873 | 2.6 | 1.51 | 1,642 | 421 | 20,000,000 |
| L stage 2 | 300 | 1.71 | 1,922 | 4.8 | 1.27 | 1,655 | 486 | 10,000,000 |
| F stage 1 | 210 | 1.66 | 1,585 | 0.7 | 1.53 | 1,523 | 422 | 40,000,000 |
| F stage 2 | 210 | 1.53 | 1,741 | 1.8 | 1.33 | 1,622 | 485 | 20,000,000 |
| M stage 1 | 158 | 2.41 | 2,303 | 4.5 | 1.55 | 1,844 | 596 | 3,000,000 |
| M stage 2 | 158 | 3.72 | 2,883 | 23.9 | 1.27 | 1,682 | 507 | 10,000,000 |
| S stage 1 | 48 | 2.54 | 2,178 | 2.2 | 1.87 | 1,867 | 463 | 3,000,000 |
| S stage 2 | 48 | 3.83 | 2,824 | 16.2 | 1.39 | 1,700 | 358 | 10,000,000 |
| XS stage 1 | 11 | 4.32 | 2,702 | 4.1 | 2.3 | 1,973 | 573 | 1,000,000 |
| XS stage 2 | 11 | 5.88 | 3,463 | 21.4 | 1.49 | 1,745 | 418 | 7,000,000 |

The hand motors have the same trouble in stage 2. With a relief of 6.5 um (finger) and 10.8 um (palm) and a lead error of 2 um they reach 2,270 MPa at 0.95 Nm and 2,110 MPa at 2.2 Nm. The finger motor must not be used at its former one second peak of 1.1 Nm.

Load peaks are times that the full peak torque passes over one tooth, by ISO 6336-2 for steel of grade MQ. A lead error of 4 um is included. The model has springs for the teeth, elastic shafts and a rigid ring gear: `hardware/joint_motors/gear_teeth.py`. **EXPERT, gears:** a gear maker has to repeat this with a full ISO 6336 calculation and measure the lead of the first sun gears. Module 0.25 of XS is at the edge of what can be ground.

Fatigue, falls and impact are in none of these numbers.

Table made with `media/strength_table.py`.
