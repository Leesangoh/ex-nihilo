<h1 align="center">Ex Nihilo</h1>

<p align="center"><b>A humanoid robot from nothing. Every motor, gear, finger and controller designed from zero, then put to work in simulation.</b></p>

<p align="center"><img src="docs/img/hero.webp" width="100%" alt="Rows of our humanoid at kitchen counters, closing a dishwasher and handling bowls, all rendered"></p>

<p align="center">
<b>8</b> motor designs &nbsp;|&nbsp; <b>62</b> motors in one body &nbsp;|&nbsp; <b>16</b> of them inside each hand &nbsp;|&nbsp; <b>1.60 m, 79 kg</b> &nbsp;|&nbsp; <b>46</b> strength tests &nbsp;|&nbsp; <b>19</b> circuit boards &nbsp;|&nbsp; CAD, circuits, training code, trained networks and films, all <b>MIT</b>
</p>

<p align="center">
<a href="https://claude.ai/artifact/FPbzr3dxVoXQi6XWB83Pso">Take the motors apart</a> &nbsp;|&nbsp;
<a href="https://claude.ai/artifact/C1p5j26NSbXdNQKrnUitdd">Turn the robot in 3D</a> &nbsp;|&nbsp;
<a href="https://claude.ai/artifact/EGcGBLandR4vnDNpkDtN1R">Turn the hand in 3D</a> &nbsp;|&nbsp;
<a href="https://claude.ai/artifact/Dju2gFdmFAk3QYZ6Udbw31">Drive the robot with your arrow keys</a>
</p>

> **Everything here is simulation and calculation. Do not build this robot as it is.** Nothing was made or measured, no engineer has reviewed it, and it falls when its power is cut. Read [docs/safety_review.md](docs/safety_review.md) and [docs/review_followup.md](docs/review_followup.md) first.

> [!NOTE]
> **Corrected on 30 December 2026.** The thighs, shins, arms, feet and head had been drawn solid but simulated with the weight of hollow parts, the shins failed their loads, and about 25 parts per side could not be put into place. They are drawn again: hollow, tested, and every part has a calculated way in. The robot weighs 79 kg now, not 72 kg. How to build it, from loose parts to the first step: [docs/assembly_manual.md](docs/assembly_manual.md). The scores in chapter 7 with hundreds of trials are from the old weight. New ones are under them.

## 1. It starts with a motor

No motor was picked from a catalogue. This is the knee motor: 262 parts, from the copper windings to the last screw, 300 Nm at the peak.

<img src="docs/img/motor_build.webp" width="100%" alt="The 300 Nm motor going together and coming apart">

Inside, two stages of planetary gears turn 23 turns of the rotor into one turn of the knee. The ring gears are drawn clear here so that you can see the planets run.

<img src="docs/img/motor_run.webp" width="100%" alt="Rotor, sun gears, planets and carriers turning">

## 2. Then seven more

One size does not fit a hip and a fingertip, so there are eight. Shown at the same scale, with peak torque, or push for the linear one.

<img src="docs/img/motor_family.webp" width="100%" alt="Eight motors side by side, turning">

<table><tr>
<td width="34%"><img src="docs/img/wrist_run.webp" alt="Cut through the wrist motor while the rod moves"></td>
<td><b>W, the wrist motor.</b> Cut open. The rotor is hollow and turns a ball nut, which pushes the rod down the middle with up to 870 N. Two of them side by side tilt the hand in two directions, so the wrist itself stays slim.<br><br>
<table>
<tr><th>Motor</th><th>Where</th><th>In the robot</th></tr>
<tr><td>L</td><td>knees</td><td>2</td></tr>
<tr><td>F</td><td>hips and waist, forward bend</td><td>3</td></tr>
<tr><td>M</td><td>shoulders, elbows, ankles, hips and waist sideways</td><td>11</td></tr>
<tr><td>S</td><td>turning waist, hips and upper arms, ankles sideways</td><td>7</td></tr>
<tr><td>XS</td><td>neck, turning forearms</td><td>3</td></tr>
<tr><td>W</td><td>wrists</td><td>4</td></tr>
<tr><td>Palm, Finger</td><td>hands</td><td>32</td></tr>
</table></td>
</tr></table>

## 3. A dexterous hand with every motor inside it

No tendons, and no motors hidden in the forearm. All 16 motors sit in the palm and the fingers.

<table><tr>
<td width="50%"><img src="docs/img/hand_xray.webp" alt="The hand turns, its shell fades and 16 orange motors appear"></td>
<td width="50%"><img src="docs/img/hand_build.webp" alt="The hand comes apart into its 98 parts and goes back together"></td>
</tr><tr>
<td>The shell fades. Orange is a motor: 5 large ones and 11 small ones</td>
<td>98 parts</td>
</tr><tr>
<td><img src="docs/img/hand_move.webp" alt="Fingers close one after another, fist, pinch, open"></td>
<td><img src="docs/img/hand_pinch.webp" alt="Thumb meets index finger, then middle finger, then both"></td>
</tr><tr>
<td>Every finger moves by itself</td>
<td>Pinch with the index finger, with the middle finger, and with both</td>
</tr></table>

- 20 joints, 16 of them driven. The thumb has 4 motors. Each finger has 3: swing, bend at the root, bend in the middle. A rod carries the last joint along.
- Up to 1.4 Nm at the finger root and 0.8 Nm at the middle joint.
- A camera looks out of the palm.
- In these pictures the joints follow a script, within their limits and without touching where they should not. For the hand working by physics and a trained network, see chapter 7.

## 4. Put together

More than 1,100 parts. Motors and bones first, then the covers.

<p align="center"><img src="docs/img/robot_build.webp" width="62%" alt="The robot assembles itself from its parts"></p>

## 5. Will it hold?

30 load cases at peak load. Six of them:

<img src="docs/img/stress.webp" width="100%" alt="Six metal parts bending under load, coloured by stress">

Red means 60 % of the yield strength or more. The bending is drawn much larger than it is. All 30 meet their targets by calculation, the closest one with 1.53 against 1.5. The factors leave out sharp inner corners and bolt rims, and that matters. All results: [docs/strength.md](docs/strength.md).

## 6. Its own electronics

Nineteen circuit boards, drawn for this robot in KiCad. The joint drives are rings that sit inside the motors.

<table><tr>
<td width="50%"><img src="docs/img/board_drive_S.webp" alt="Ring-shaped drive board of motor S"></td>
<td width="50%"><img src="docs/img/board_hand.webp" alt="Hand board with 16 sensor plugs along its edges"></td>
</tr><tr>
<td>Drive of the turning joints, 58 mm wide, 48 A peak</td>
<td>One board drives all 16 motors of a hand</td>
</tr></table>

- Six motor drives, one hand board, two boards for the power box and ten small ones for sensors and battery: 5,962 parts of 203 kinds in the whole robot, every one chosen, placed and routed.
- Gallium nitride power chips, a 50 kHz control loop, two angle sensors per joint, CAN-FD.
- Battery protection, a fuse for every limb, and an emergency stop with two separate hardware timers. It lets the robot sit down first and then cuts the power.
- Programs for the joint drives and the power box in C, tested against simulated hardware.
- Schematics, layouts, order files, parts lists, circuit simulations and the wiring list are all here: [docs/electronics.md](docs/electronics.md).

The rule check finds no errors, but a second look found eight faults that it cannot see, and seven of them are changed so far. No board has been ordered or powered yet. Do not order them before an electronics engineer has been through them.

## 7. It learns to work

Two networks run together in MuJoCo. Nothing holds the robot or the dishes from outside. **Balance** moves legs and waist, walks, squats and leans whatever the arms do. **Dishes** moves the right arm and all 16 hand motors.

<table><tr>
<td width="50%"><img src="docs/img/cup.webp" alt="The robot takes a cup and sets it upside down in the rack"></td>
<td width="50%"><img src="docs/img/plate.webp" alt="The robot takes a plate and stands it in the lower rack"></td>
</tr></table>

| Whole robot, random errors in place, weight, friction and sensors | motions used in training | motions never seen |
|---|---|---|
| Cup into the upper rack | 758 / 760 (99.7 %) | 212 / 212 |
| Plate into the lower rack | 499 / 524 (95 %) | 151 / 161 (94 %) |
| Robot fell | 0 | 1, in a plate trial |

1. A planner makes about a thousand reference motions with inverse kinematics and keeps those that work when played back with nothing disturbed.
2. The balance network is frozen. Arm and hand learn small corrections to the plan while the whole robot stands on its own feet and sways.
3. Weight, friction, places, sensor errors and delays change from robot to robot.

With the plan alone, the plate job works 16 of 524 times. The table was measured at 72 kg, before the weight was corrected.

**At the corrected weight of 79 kg**, without new training: cup 63 of 64, plate 62 of 64 with the commands below. With the real programs of motors, hands, power box and computer in the loop, from the key to the dish in the rack: cup 30 of 30, plate 27 of 30. The three plate trials that failed worked at the old weight. In two of them the plate fell. The networks should be trained again at the new weight.

 Learning with the whole body in the loop took the cup job from 603 to 696 of 700, on the version that it was trained on. One GPU, about 2 hours per job.

```bash
cd training && bash setup.sh && . ./env.sh
python whole_cup.py --body ../policies/balance.pt --cup ../policies/cup.pt   --job cup   --trials 64 --jobs 8
python whole_cup.py --body ../policies/balance.pt --cup ../policies/plate.pt --job plate --trials 64 --jobs 8
```

No GPU is needed for this. Training: see [training/README.md](training/README.md).

## 8. The films

| Film | How the robots move |
|---|---|
| [loop/loop_in_simulation.mp4](loop/loop_in_simulation.mp4), 70 s, also the picture at the top | Follows Figure's film "The Loop" shot by shot. **The robots in front replay motion that we read from that film.** They are not controlled by a learned policy |
| [film/dish_hall_film.mp4](film/dish_hall_film.mp4), 27 s, also the two pictures in chapter 7 | Every robot moves by physics and the trained networks in this repository |

Inspired by "The Loop" by Figure, in which hundreds of robots practise in hundreds of kitchens. Robot, motors, hand, suit, hall and controllers are our own work. No file, CAD model or logo of Figure is in here, and Figure has nothing to do with this project. Camera paths and foreground motion of the 70 second film were measured from their public video.

## What is in here

| Folder | Content |
|---|---|
| `hardware/` | The robot, eight motor designs, the hand and the suit: STEP, editable sources, parts lists, calculations. Start with [hardware/README.md](hardware/README.md) |
| `hardware/electronics/` | 19 boards: KiCad files, order files, simulations, wiring |
| `firmware/` | Programs for joint drives, hands and power box, with their tests |
| `computer/` | Programs of the robot computer: data lines, walking, dishes, cameras, first set-up |
| `simulation/` | The whole robot with these same programs, circuit by circuit |
| `tools/` | Write the chips, print the markers, measure the lenses, check the assembly |
| `training/` | Physics models, planners, PPO, scoring |
| `policies/` | The trained networks |
| `film/` | The 27 second film: Blender scene and the recorded motion |
| `loop/` | The 70 second film: scene, cameras, motion and the scripts behind them |
| `media/` | The scripts behind the moving pictures on this page |
| `web/` | Drive the robot with the arrow keys in a browser |
| `docs/` | Safety review, limits, third-party software |

The robot, its motors, the code and this page were made in conversation with Claude, an AI model, by Sangoh Lee.

## What is not true yet

- Plates slip in about 1 of 15 trials, mostly when the hand is slippery, or land on top of a wire instead of between two.
- Plate motions that bend the wrist to within 6 degrees of its limit were left out. The trained robot failed twice as often there.
- Once the plate stands, a fixed rule takes over the arm: the learned correction is held and fades out over a second. Left alone, the network pulled the hand away at 2 m/s, because it was never rewarded for a calm hand afterwards.
- Nothing was built or measured. Masses, torques, heat and strength are calculated.
- The strength factors leave out sharp inner corners and the rims of bolts. In about half of the tests, small spots at such corners are above the yield strength. They need a radius before anyone makes the parts.
- Every part now has a design, but nobody has built or powered any of it. Expect the first boards to need changes. The way from here: [docs/buildable_plan.md](docs/buildable_plan.md).
- The battery holds 0.47 kWh and the computer may use 60 W. The robot's own hands can still get close to its stop button. These and other open points of the chest: 19 to 24 in [docs/review_followup.md](docs/review_followup.md).
- When the power goes, the robot falls. In simulation its chest hits the ground at 3 to 5 m/s, or 2.4 to 3.4 m/s after the sitting motion of the emergency stop. There are no brakes. Every test needs a tether from the ceiling.
- The programs ran against simulated hardware only, never on a real chip.
- The moving pictures of the hand show it before its thumb was reshaped and before the board was put on its back.
- The thumb pad meets the pads of the index and middle finger. It only brushes the side of the ring finger and misses the little finger by about 4 cm.
- In the scores the robot knows where cup and plate are, within about 1.5 cm. A program that finds them with the two head cameras and printed markers exists. It worked in the few simulated runs that were made with it.
- The rack and the door are already open, the dishes are clean and dry, and the plate stand is on the robot's right.
- Fingers sink up to about 4 mm into cup and plate at the tightest moments. Real pads are softer than steel but this is still a simplification.
- The hand does not collide with the legs in the physics. Checked afterwards in 63 plate trials: the hand stayed clear, the plate brushed the hip in 4.
- The controllers were trained on an earlier version that is about 9 kg lighter. The moving pictures and films show the robot before the chest was opened up and before the calves became wider.
- In the film, 50 kitchens are simulated and shown eight times. Dishes that nobody touches are scenery.

## Licence

[MIT](LICENSE) for everything made for this project: designs, code, networks, films. Other people's software keeps its own licence, for example MuJoCo in `web/` (Apache-2.0). Textures come from Poly Haven (CC0) and are downloaded by a script. The motion and camera paths in `loop/` were measured from Figure's public video, so check the rights before you reuse those. Details: [docs/THIRD_PARTY.md](docs/THIRD_PARTY.md).
