# What is not true yet

Everything in this repository is drawn, calculated or simulated. This page is the full list of what that hides. The main points are also in the [README](../README.md).

- Plates fall or miss in 2 of 64 trials with the whole body, and in 3 of 30 with the real programs of motors, hands and power box in the loop. Mostly the hand is slippery, or the plate lands on top of a wire instead of between two.
- Plate motions that bend the wrist to within 6 degrees of its limit were left out. The trained robot failed twice as often there.
- Once the plate stands, a fixed rule takes over the arm: the learned correction is held and fades out over a second. Left alone, the network pulled the hand away at 2 m/s, because it was never rewarded for a calm hand afterwards.
- Nothing was built or measured. Masses, torques, heat and strength are calculated.
- The strength factors leave out sharp inner corners and the rims of bolts. In three tests a few points are still above the yield strength, see [strength.md](strength.md).
- The drawings, fits and tolerances were made by a program from rules. No engineer checked them, and no shop has seen them. The same is true for the gear data, the winding tables, the sewing patterns and the specifications of the special parts.
- Every part now has a design, but nobody has built or powered any of it. Expect the first boards to need changes. The way from here: [docs/buildable_plan.md](buildable_plan.md).
- The battery holds 0.47 kWh and the computer may use 60 W. The robot's own hands are kept 12 cm away from its stop button by the program only, not by a mechanical stop. These and other open points of the chest: 19 to 24 in [docs/review_followup.md](review_followup.md).
- When the power goes, the robot falls. In simulation its chest hits the ground at 3 to 5 m/s, or 2.4 to 3.4 m/s after the sitting motion of the emergency stop. There are no brakes. Every test needs a tether from the ceiling.
- The programs ran against simulated hardware only, never on a real chip.
- The moving pictures of the hand show it before its thumb was reshaped and before the board was put on its back.
- The thumb pad meets the pads of the index and middle finger. It only brushes the side of the ring finger and misses the little finger by about 4 cm.
- In the scores the robot knows where cup and plate are, within about 1.5 cm. A program that finds them with the two head cameras and printed markers exists. It worked in the few simulated runs that were made with it.
- The rack and the door are already open, the dishes are clean and dry, and the plate stand is on the robot's right.
- Fingers sink up to about 4 mm into cup and plate at the tightest moments. Real pads are softer than steel but this is still a simplification.
- The hand does not collide with the legs in the physics. Checked afterwards in 63 plate trials: the hand stayed clear, the plate brushed the hip in 4.
- The controllers were trained on an earlier version that is about 9 kg lighter. The moving pictures and films show the robot before the chest was opened up and before the calves became wider. The still pictures show it before the back of the chest became 20 mm deeper.
- In the film, 50 kitchens are simulated and shown eight times. Dishes that nobody touches are scenery.
- The chest was made 20 mm deeper at the back so that a carrier board on sale fits (AVerMedia D333). Its sockets, holes and the thickness of the module are taken from pictures and from an older module, not from a 3D file of the maker. The way of the board through the back lid was checked without its cables. There are no cameras in the palms.
- The wires have both ends, their kind and a length with slack, but their way along the limbs is not drawn in 3D. The first robot will show where a clip or a longer wire is needed.
- The [shopping list](../hardware/shopping_list.csv) has an order number for every electronic part, but 41 magnets, pins, rings and balls are sizes that somebody has to make. They are specified, and nobody asked for an offer yet. The knee motor was changed to a bearing on sale (IKO CRBS808V, 80 x 96 x 8).

## Scores before the weight was corrected

On 30 December 2026 the weight went from 72 kg to 79 kg. The thighs, shins, arms, feet and head had been drawn solid but simulated with the weight of hollow parts, the shins failed their loads, and about 25 parts per side could not be put into place. They are drawn again. The scores with hundreds of trials are from the old weight.

| Whole robot, random errors in place, weight, friction and sensors | motions used in training | motions never seen |
|---|---|---|
| Cup into the upper rack | 758 / 760 (99.7 %) | 212 / 212 |
| Plate into the lower rack | 499 / 524 (95 %) | 151 / 161 (94 %) |
| Robot fell | 0 | 1, in a plate trial |

How the training works:

1. A planner makes about a thousand reference motions with inverse kinematics and keeps those that work when played back with nothing disturbed.
2. The balance network is frozen. Arm and hand learn small corrections to the plan while the whole robot stands on its own feet and sways.
3. Weight, friction, places, sensor errors and delays change from robot to robot.

With the plan alone, the plate job works 16 of 524 times.

The three plate trials of 30 that failed at 79 kg worked at the old weight. In two of them the plate fell. The networks should be trained again.
