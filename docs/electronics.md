# Electronics

Nine circuit boards, drawn in KiCad, with every part chosen, placed and routed. The program for the joint drives and the one for the power box are written and tested against simulated hardware.

**Nothing here was ordered, soldered or powered.** The rule check of KiCad finds no error and no open connection on any board, and each board matches its schematic. That proves the drawing is consistent. It does not prove that the circuit works. An electronics engineer has to review all of it before the first board is ordered.

<table><tr>
<td width="50%"><img src="img/board_drive_S.webp" alt="Ring-shaped drive board of motor S with its parts"></td>
<td width="50%"><img src="img/board_power_switch.webp" alt="Switch board of the power box with fuses, capacitors and connectors"></td>
</tr><tr>
<td>Drive of motor S. The ring is 58 mm wide and sits inside the motor. The power chips have no 3D model in the library, so only their pads show</td>
<td>Switch board of the power box. Fuses, contacts and lugs are shown as pads</td>
</tr></table>

## The boards

| Board | In the robot | Size | Layers | What it does |
|---|---|---|---|---|
| `drive_L` | 2 | disc, 106 mm | 8 | knee motors, 146 A peak |
| `drive_F` | 3 | ring, 110 mm | 8 | hips and waist forward, 127 A peak |
| `drive_M` | 11 | ring, 75 mm | 8 | shoulders, elbows, ankles, 98 A peak |
| `drive_S` | 7 | ring, 58 mm | 8 | turning joints, 48 A peak |
| `drive_XS` | 3 | ring, 41 mm | 8 | neck, forearms, 6 A peak |
| `drive_W` | 4 | 46 x 20 mm | 8 | wrist motors, in the forearm |
| `hand_drive` | 2 | 72 x 60 mm | 6 | all 16 motors of one hand |
| `power_switch` | 1 | 82 x 65 mm | 6 | battery protection, main switch, fuses, brake resistor |
| `power_supply` | 1 | 82 x 65 mm | 6 | emergency stop timers, 24 V, 18 V, 12 V and 5 V, watch controller |

5,519 parts of 191 kinds in the whole robot: [hardware/electronics/fab/parts_whole_robot.csv](../hardware/electronics/fab/parts_whole_robot.csv). Order files (Gerber, drill, positions, parts) for each board are next to it.

Where they sit in the 3D models: the drive boards are inside [the motors](https://claude.ai/artifact/FPbzr3dxVoXQi6XWB83Pso), each part at its place on the board, with pockets above the tall parts and a heat pad on every power chip. The least gap between a part and grounded metal is 0.4 mm. The hand board is in [the hand](https://claude.ai/artifact/EGcGBLandR4vnDNpkDtN1R), wrist boards and power box are in [the robot](https://claude.ai/artifact/C1p5j26NSbXdNQKrnUitdd). Wires are not drawn.

## One joint drive

| Function | Part |
|---|---|
| Controller | STM32G431, 170 MHz, 3.1 mm wide |
| Power | EPC23102 gallium nitride half bridges, 4 in parallel per phase in L, F and M, 2 in S, 1 in XS and W |
| Current | one shunt per phase with an INA241A3 amplifier |
| Angle | MA600A, one on the motor side, one on the output side |
| Temperature | PT1000 in the winding, NTC on the housing, three 130 °C PTC in the winding that cut the drive off without any program |
| Bus | CAN-FD, TJA1042TK/3 |
| Stop | two separate lines. Each one alone takes the gate supply away from the power chips, with no program involved |

The loop runs at 50 kHz, the switches at 100 kHz.

## Power and stop

Battery 13s2p, 46.8 V. A BQ76952 watches every cell. A 100 A fuse, six switches, a pre-charge path and one fuse per branch follow. When the robot brakes hard and the voltage climbs past 56.9 V, a comparator sends the energy into a brake resistor.

**Pressing the stop button does not cut the power at once.** The drives first play a stored motion that lets the robot sit down, about 2.2 s. Two timers that have nothing to do with any program then switch the motors off, after 2.5 and 3.0 s (2.3 to 4.0 s with the tolerances of the parts).

The reason is that the robot falls when its motors go limp. In simulation the top of the chest reaches 3.0 to 5.3 m/s. Shorting the windings, the usual advice, made it no better. With the sitting motion it is 2.4 to 3.4 m/s. **That is still a fall. A real robot of this kind needs a tether from the ceiling for every test.**

## What was simulated

| Check | Result |
|---|---|
| Pre-charge of the bus | 95 % after 0.41 s |
| Brake resistor at 1 kW of returned power | bus stays between 55.6 and 56.9 V |
| 24 V and 18 V supplies | loop 26 to 37 kHz, phase margin 46 to 50 degrees |
| Bus ripple at peak torque, peak to peak | L 3.8 V, F 8.5 V, M 8.2 V, S 5.4 V, XS 1.6 V |
| Wiring | 12.7 m of cable pairs, 0.98 kg, largest drop 1.6 V at the knee |
| Bus load | commands at 489 to 732 Hz with 70 % load, four CAN-FD lines |

## Programs

| Folder | What it does | How it was tested |
|---|---|---|
| [firmware/joint_drive](../firmware/joint_drive) | current control, position control, limits, faults, sit-down motion | 14 kB for the real chip, but run only against a simulated motor: current step in 320 µs, end stops, broken sensors, silent bus, lost battery while braking |
| [firmware/power_box](../firmware/power_box) | start-up order, pre-charge, stop, faults | against a simulated power box |

Run the tests with a C compiler: see the first lines of `test_drive.c` and `test_watch.c`.

## What is missing or uncertain

1. No board exists. Heat, noise, switching spikes and current sharing between parallel power chips can only be found on a bench. The maker's data sheet does not describe parallel use.
2. The large copper of the switch board was not checked for heat at 100 A. It needs 2 oz copper.
3. Motor W: its winding data are assumed, so its drive is a copy of the XS circuit.
4. The hand board did not fit into the palm. It sits under a cover on the back of the hand, 6 mm above the skin. Its two low parts differ from the first order list: the coil must be 1.8 mm high or less, and the bus wires are soldered, without a plug.
5. Not written: the program of the hand board, the settings of the battery chip, calibration of motors and sensors, the CAN driver on the computer.
6. The time that the control loop needs on the real chip was never measured.
7. The two boards of the power box are joined by a 20 wire ribbon cable. The rows of the two connectors are swapped, so one plug has to be pressed on from the other side of the ribbon. Check pin 1 to pin 1 with a meter before power.
8. The hand board cannot read the temperature sensors of the hand motors. This was forgotten and is not fixed.
9. No emission or insulation test, no functional safety assessment. The stop is built with two channels but was never judged against a standard.

## Order of work

1. One `drive_S` on a bench with a current-limited supply: supply rails, then switching without a motor, then current control on a coil.
2. Both stop lines and the temperature cut-off, before the first turn of a motor.
3. The power box without a battery, from a laboratory supply.
4. `drive_L`, `drive_F` and `drive_M` with heat measurements at rising current.
5. The hand board, then the battery.

A lithium battery of this size can burn and start fires, and 100 A at 50 V melts tools. This is work for people who have done it before.
