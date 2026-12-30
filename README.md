<h1 align="center"><img src="docs/img/cover.webp" width="100%" alt="Ex Nihilo. A humanoid robot, half in its white covers, half clear so that the orange motors inside show"></h1>

<p align="center"><b>A full-size humanoid robot, designed from the motors up, then taught to load a dishwasher in simulation.</b><br>
CAD, circuits, firmware, training code, trained networks, build manual. All of it is here, under MIT.</p>

<p align="center">
<a href="https://claude.ai/artifact/Dju2gFdmFAk3QYZ6Udbw31"><img src="docs/img/btn_drive.svg" height="35" alt="Drive the robot"></a>
<a href="https://claude.ai/artifact/C1p5j26NSbXdNQKrnUitdd"><img src="docs/img/btn_robot.svg" height="35" alt="Turn it in 3D"></a>
<a href="https://claude.ai/artifact/FPbzr3dxVoXQi6XWB83Pso"><img src="docs/img/btn_motors.svg" height="35" alt="Open the motors"></a>
<a href="https://claude.ai/artifact/EGcGBLandR4vnDNpkDtN1R"><img src="docs/img/btn_hand.svg" height="35" alt="Turn the hand"></a>
<a href="docs/assembly_manual.md"><img src="docs/img/btn_build.svg" height="35" alt="Build manual"></a>
</p>

<p align="center"><img src="docs/img/numbers.webp" width="100%" alt="8 motor designs, 62 motors in total, 16 of them in each hand, 19 circuit boards, 46 strength tests, 1.60 m tall, 79 kg"></p>

> [!WARNING]
> **Simulation and calculation only. Nobody has built this robot, and no engineer has reviewed it.** Do not build it as it is. It falls when its power is cut. Read [safety_review.md](docs/safety_review.md) and [limits.md](docs/limits.md) first.

<p align="center"><img src="docs/img/hero.webp" width="100%" alt="Rows of our humanoid at kitchen counters, closing a dishwasher and handling bowls, all rendered"></p>
<p align="center"><sub>Rendered. Our robot, shot by shot after Figure's film "The Loop". The robots in front replay motion read from that film. Full film: <a href="loop/loop_in_simulation.mp4">70 seconds</a></sub></p>

## It starts with a motor

The knee needs 300 Nm at its peak. No motor was picked from a catalogue, so here is one: 262 parts, from the copper windings to the last screw.

<img src="docs/img/motor_build.webp" width="100%" alt="The 300 Nm motor going together and coming apart">

Two stages of planetary gears turn 23 turns of the rotor into one turn of the knee.

<img src="docs/img/motor_run.webp" width="100%" alt="Rotor, sun gears, planets and carriers turning">

## Then seven more

A hip and a fingertip need different motors. All eight at the same scale, with their peak torque, or push for the linear one.

<img src="docs/img/motor_family.webp" width="100%" alt="Eight motors side by side, turning">

## And this is where they go

30 motors in the body, 32 more in the hands. Orange is a motor. The ones in the hands sit behind their covers here, so the hand gets its own chapter next.

<img src="docs/img/anatomy.webp" width="100%" alt="The robot with clear covers. Lines name the motor of each joint: neck XS, shoulder M and M, upper arm S, elbow M, forearm XS, wrist W and W, hand 16 motors, waist F, M and S, hip F, M and S, knee L, ankle M and S">

## A hand with every motor inside it

No tendons, and no motors hidden in the forearm. 20 joints, 16 driven, a camera in the palm.

<table><tr>
<td width="50%"><img src="docs/img/hand_xray.webp" alt="The hand turns, its shell fades and 16 orange motors appear"></td>
<td width="50%"><img src="docs/img/hand_build.webp" alt="The hand comes apart into its parts and goes back together"></td>
</tr><tr>
<td align="center"><sub>5 larger motors in the palm, 11 small ones in thumb and fingers</sub></td>
<td align="center"><sub>Every part, out and back in</sub></td>
</tr><tr>
<td><img src="docs/img/hand_move.webp" alt="Fingers close one after another, fist, pinch, open"></td>
<td><img src="docs/img/hand_pinch.webp" alt="Thumb meets index finger, then middle finger, then both"></td>
</tr><tr>
<td align="center"><sub>Each finger moves by itself</sub></td>
<td align="center"><sub>Pinch with index finger, middle finger, both</sub></td>
</tr></table>

## It is meant to go together

<table><tr>
<td width="46%"><img src="docs/img/robot_build.webp" alt="The robot assembles itself from its parts"></td>
<td valign="top">
<br>
<b>From loose parts to the first step, in one manual.</b> Every part on the parts lists has its place in it.<br><br>
A program takes the finished model apart again and looks for a way out for 97 pairs of parts that have to pass each other. It finds one for each.<br><br>
Another one looks at the thread of each of the 635 screws.<br><br>
Each of the 347 parts to be made has a <a href="hardware/parts/README.md">3D file and a draft drawing</a> with fits, threads and tolerances. The 41 special magnets, pins and rings <a href="docs/made_to_order.md">are specified</a>, and so are the <a href="hardware/gears/README.md">gears</a>, the <a href="docs/winding.md">windings</a> and the <a href="hardware/jigs/README.md">tools</a> for putting the motors together.<br><br>
Where a person of the trade has to decide or to sign, the manual says <b>EXPERT</b>.<br><br>
<a href="docs/assembly_manual.md"><b>Assembly manual</b></a><br>
<a href="hardware/shopping_list.csv">Shopping list: 809 lines, from the wires to the last screw</a>, <a href="docs/shopping.md">how to read it</a><br>
<a href="docs/complete_list.md">Everything you need, on one page</a><br>
<a href="docs/buildable_plan.md">The way to a first real robot</a>
</td>
</tr></table>

## Will it hold?

46 load cases at peak load. These six, with the bending drawn much larger than it is:

<img src="docs/img/stress.webp" width="100%" alt="Six metal parts bending under load, coloured by stress">

By calculation all of them reach their targets, the closest one with 1.53 against 1.5. The first shin did not. In the calculation it gave way at 15 % of its load, so it was drawn again. The figures leave out sharp inner corners and bolt rims, and that matters: [strength.md](docs/strength.md).

## Its own electronics

<table><tr>
<td width="33%"><img src="docs/img/board_drive_S.webp" alt="Ring-shaped drive board of motor S"></td>
<td width="33%"><img src="docs/img/board_hand.webp" alt="Hand board with 16 sensor plugs along its edges"></td>
<td width="33%"><img src="docs/img/board_power_switch.webp" alt="Power switch board with large contacts and capacitors"></td>
</tr><tr>
<td align="center"><sub>A 48 A drive, shaped as a ring to fit inside its motor</sub></td>
<td align="center"><sub>One board for all 16 motors of a hand</sub></td>
<td align="center"><sub>Battery protection, main switch and fuses</sub></td>
</tr></table>

Nineteen boards in KiCad with order files, 5,982 components in the whole robot, a 50 kHz control loop on gallium nitride chips, CAN-FD, and an emergency stop on two separate lines. The firmware is in C and was tested against simulated hardware. No board has been ordered or powered: [electronics.md](docs/electronics.md).

## Then it does the dishes

Two networks run together in MuJoCo. One keeps the whole body on its feet. The other moves the right arm and the 16 motors of its hand. Nothing holds the robot or the dishes from outside.

<table><tr>
<td width="50%"><img src="docs/img/cup.webp" alt="The robot takes a cup and sets it upside down in the rack"></td>
<td width="50%"><img src="docs/img/plate.webp" alt="The robot takes a plate and stands it in the lower rack"></td>
</tr></table>

| At 79 kg, with random errors in place, weight, friction and sensors | Cup | Plate |
|---|---|---|
| Whole robot in physics | **63&nbsp;/&nbsp;64** | **62&nbsp;/&nbsp;64** |
| The same, with the real programs of motors, hands, power box and computer in the loop, from the key to the dish in the rack | **30&nbsp;/&nbsp;30** | **27&nbsp;/&nbsp;30** |

The networks learned at a lower weight and were not trained again since. More scores, and how the training works: [limits.md](docs/limits.md), [training/README.md](training/README.md).

## Run it

No GPU needed.

```bash
git clone https://github.com/Leesangoh/ex-nihilo && cd ex-nihilo/training
bash setup.sh && . ./env.sh
python whole_cup.py --body ../policies/balance.pt --cup ../policies/cup.pt --job cup --trials 64 --jobs 8
```

Swap `cup` for `plate` to see the other job. To drive the robot with your arrow keys on your own computer, run `python -m http.server -d web` in the main folder and open `localhost:8000`.

## What is in here

| Folder | |
|---|---|
| [`hardware/`](hardware/README.md) | Robot, eight motors, hand and suit: STEP files, editable sources, parts lists |
| [`hardware/electronics/`](docs/electronics.md) | 19 boards: KiCad, order files, simulations, wiring |
| `firmware/` | Joint drives, hands and power box, with their tests |
| `computer/` | Walking, dishes, cameras, first set-up |
| [`training/`](training/README.md) | Physics models, planners, PPO, scoring |
| `policies/` | The trained networks |
| `simulation/` | The whole robot with the real programs, circuit by circuit |
| `tools/` | Assembly and screw checks, chip writing, markers, lenses |
| `film/`, `loop/`, `media/` | The [27 second film](film/dish_hall_film.mp4), the [70 second film](loop/loop_in_simulation.mp4), and the scripts behind every picture here |
| `web/` | Drive the robot in a browser |
| `docs/` | Build manual, strength, electronics, safety, limits |

## What is not true yet

- Nothing was built or measured. Weight, torque, heat and strength are calculated.
- There are no brakes. When the power goes, the robot falls. Every test needs a tether from the ceiling.
- The programs have never run on a real chip.
- In the scores the robot knows where cup and plate are, within about 1.5 cm. Finding them with its cameras worked in a few simulated runs.
- The rack and the door are already open, and the dishes are clean and dry.
- The cover and the picture with the motor names show the robot as it is now. The films and the other moving pictures show an earlier version with slimmer calves.

The full list is longer and worth reading: [limits.md](docs/limits.md).

## Thanks and licence

Inspired by "The Loop" by Figure, in which hundreds of robots practise in hundreds of kitchens. Figure has nothing to do with this project, and no file, CAD model or logo of Figure is in here. Camera paths and foreground motion of the 70 second film were measured from their public video, so check the rights before you reuse `loop/`.

Made by Sangoh Lee in conversation with Claude, an AI model.

[MIT](LICENSE) for everything made for this project. Other people's software keeps its own licence: [THIRD_PARTY.md](docs/THIRD_PARTY.md).
