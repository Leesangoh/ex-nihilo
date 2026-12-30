# Electronics

Nineteen circuit boards, drawn in KiCad, with every part chosen, placed and routed: nine for power and control, ten small ones for sensors and the battery. All programs are written and tested against simulated hardware.

**Nothing here was ordered, soldered or powered.** The board check of KiCad finds no error and no open connection, and each board matches its schematic. The schematic check complains only about the outputs of the power chips that are joined on purpose in L, F, M and S. That shows the drawing is consistent. It does not show that the circuit works. A second look by another AI agent found eight faults that this check had missed, two of them a direct short in the knee and hip motors. They were changed on 29 December 2026, see the end of this page. An electronics engineer has to review all of it before the first board is ordered.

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

The ten small boards (`sense_out_F`, `sense_out_M`, `sense_out_S`, `sense_finger`, `sense_palm`, `sense_palm_angle`, `sense_wrist_motor`, `sense_wrist_rods`, `battery_tap`, `battery_contacts`) carry the angle chips, the finger sensors with their temperature switch, and the fuses of the 14 cell wires.

5,982 parts in the whole robot, 161 different products, each with the number of its maker, a second source where one was found, and the LCSC number: [hardware/electronics/fab/parts_whole_robot.csv](../hardware/electronics/fab/parts_whole_robot.csv). Makers, stock and prices of 21 December 2026 are in [products.csv](../hardware/electronics/fab/products.csv). Order files (Gerber, drill, positions, parts) for each board are next to it.

Where they sit in the 3D models: the drive boards are inside [the motors](https://claude.ai/artifact/FPbzr3dxVoXQi6XWB83Pso), each part at its place on the board, with pockets above the tall parts and a heat pad on every power chip. The least gap between a part and grounded metal is 0.4 mm. The hand board is in [the hand](https://claude.ai/artifact/EGcGBLandR4vnDNpkDtN1R), wrist boards, the power box with its two boards and the two brake resistors are in [the robot](https://claude.ai/artifact/C1p5j26NSbXdNQKrnUitdd). Wires are not drawn. Their weight is in the physics model.

## One joint drive

| Function | Part |
|---|---|
| Controller | STM32G431, 170 MHz, 3.1 mm wide |
| Power | EPC23102 gallium nitride half bridges, 4 in parallel per phase in L, F and M, 2 in S, 1 in XS and W |
| Current | one shunt per phase. Amplifier INA241A3 (gain 50), on M an INA241A1 (gain 10), because its shunt of 1 mOhm is four times larger |
| Angle | MA600A, one on the motor side, one on the output side |
| Temperature | PT1000 in the winding, NTC on the housing, three 130 °C PTC in the winding. When one of them passes 4 kΩ, at 145 °C at the latest, one stop line drops without any program. The program limits the current earlier |
| Bus | CAN-FD, TJA1042TK/3 |
| Stop | two separate lines. Each one alone takes the gate supply away from the power chips, with no program involved |

The loop runs at 50 kHz, the switches at 100 kHz.

## Power and stop

Battery 13s2p, 46.8 V. A BQ76952 watches every cell. A 100 A fuse, six switches, a pre-charge path and one 40 A fuse per limb follow. Where the wire of a limb gets thinner, a second fuse of 20 A sits in the cable. When the robot brakes hard and the voltage climbs past 56.9 V, a comparator sends the energy into two brake resistors on the side walls of the chest. If the switch of that resistor fails closed, a 10 A fuse in its wire should open, and the power box cuts the battery off when the resistor passes 110 °C, in simulation before it reaches 200 °C.

**Pressing the stop button does not cut the power at once.** The drives first play a stored motion that lets the robot sit down, about 2.2 s. Two timers that have nothing to do with any program then switch the motors off, after 2.5 and 3.0 s (2.3 to 4.0 s with the tolerances of the parts).

The reason is that the robot falls when its motors go limp. In simulation the top of the chest reaches 3.0 to 5.3 m/s. Shorting the windings, the usual advice, made it no better. With the sitting motion it is 2.4 to 3.4 m/s. **That is still a fall. A real robot of this kind needs a tether from the ceiling for every test.**

## What was simulated

| Check | Result |
|---|---|
| Pre-charge of the bus | 95 % after 0.41 s |
| Brake resistor at 1 kW of returned power | bus stays between 55.6 and 56.9 V |
| 24 V and 18 V supplies | loop 26 to 37 kHz, phase margin 46 to 50 degrees |
| Bus ripple at peak torque, peak to peak | L 3.8 V, F 8.5 V, M 8.2 V, S 5.4 V, XS 1.6 V |
| Wiring | 13.4 m of cable pairs, 1.0 kg, largest drop 1.6 V at the knee |
| Bus load | commands at 489 to 732 Hz with 70 % load, four CAN-FD lines |

## Programs

| Folder | What it does | How it was tested |
|---|---|---|
| [firmware/joint_drive](../firmware/joint_drive) | current control, position control, limits, faults, sit-down motion | 14 kB for the real chip, but run only against a simulated motor: current step in 320 µs, end stops, broken sensors, silent bus, lost battery while braking |
| [firmware/power_box](../firmware/power_box) | start-up order, pre-charge, stop, faults, battery chip | against a simulated power box |
| [firmware/hand](../firmware/hand) | 16 finger motors, sensors, force, faults | against simulated fingers |
| [computer](../computer) | fast program, walking, dishes, cameras, first set-up | whole robot simulated with these same programs, see `simulation` |

Run the tests with a C compiler: see the first lines of `test_drive.c` and `test_watch.c`.

## What is missing or uncertain

1. No board exists. Heat, noise, switching spikes and current sharing between parallel power chips can only be found on a bench. The maker's data sheet does not describe parallel use.
2. The large copper of the switch board was not checked for heat at 100 A. It needs 2 oz copper.
3. Motor W: its winding was calculated and fits its slots (`hardware/joint_motors/magnet_wire.csv`), but nobody wound one. Its drive is a copy of the XS circuit.
4. The hand board did not fit into the palm. It sits under a cover on the back of the hand, 6 mm above the skin. Its two low parts differ from the first order list: the coil must be 1.8 mm high or less, and the bus wires are soldered, without a plug.
5. The programs of the hand board, the battery chip settings, the first set-up of motors and sensors and the CAN program of the computer are written now, and pass against simulated hardware. None of them ever ran on a real chip.
6. The time that the control loop needs on the real chip was never measured.
7. The two boards of the power box are joined by a straight 20 wire ribbon cable. Conductor 4 must stay unused. The wire to the key switch comes straight from the battery lug through its own 2 A fuse, because it stays live when everything else is off.
8. Changed: each finger motor has a sensor board with a small transistor that takes the supply from its Hall sensors when the winding gets hot. The controller sees an impossible pattern and stops.
9. **The boards must be coated.** The spacing between 48 V and other copper on the outer faces is 0.13 mm or more, a value for coated boards, except at about 40 places where it is 0.09 to 0.13 mm. `source/clearance_48v.py` lists them. Inside the board it is 0.1 mm.
10. If all joints of a limb pull their continuous current at once, a leg takes 38 A and an arm 33 A, too much for a 40 A fuse in the long run. The program keeps the average of a limb below 30 A, and below 15 A behind the 20 A fuse. In the simulated walk and dish jobs the highest average was 1 A.
11. The thick wires of the limbs do not fit through the wire clamps of F, M, S and XS. Each motor has a tail of 12 cm, AWG 12, 16 or 18, crimped to the passing wire: [tails.csv](../hardware/electronics/wiring/tails.csv). Behind their fuse of 40 or 20 A these tails survive a short circuit by estimate only. Expert. Nobody checked that each splice has room beside its motor.
12. The power chip EPC23102: the robot needs 255. The older number EPC23102ENGRT is no longer made. Digi-Key had 15,947 of the present one on 30 December 2026, LCSC only 27.
13. Short circuit of the battery: see below. The fuses were chosen again for it. An expert has to confirm the calculation, and a test with one battery has to show it.
14. No emission or insulation test, no functional safety assessment. The stop is built with two channels but was never judged against a standard.

## Short circuit of the battery

The battery is 13 rows of 2 cells Molicel P50B, 54.6 V when full. One cell has about 12.8 milliohm (direct current, half full) or 6.5 milliohm (1 kHz). Strips, wires, plugs, switches and the main fuse add a few milliohm.

| Case | Resistance | Current |
|---|---:|---:|
| Direct current value of the cells | 83 + 5 milliohm | about 620 A |
| 1 kHz value of the cells, the worst first moment | 42 + 5 to 10 milliohm | about 1,050 to 1,200 A |

What opens it, in this order:

| Protection | Opens at | Breaks at most |
|---|---|---|
| Battery chip with six switches on `power_switch` | 250 A after 30 millionths of a second | current of the switches |
| Fuse of a limb, FB1 to FB7, PROSEMI DHC45-40A | melts at 1,200 A2s, about 1 ms at 1,100 A | 1,500 A at 60 V DC, by the word of the maker. 1,000 A at 63 to 85 V, tested by UL or TUV |
| Neck, FB8, Littelfuse 0885005 | 5 A | 1,500 A |
| Both supplies, F24 and F18, Schurter UMT 250, 10 A | 166 A2s | only 200 A at 63 V. For that reason a 20 A fuse (Littelfuse 997, 380 A2s, 1,000 A at 58 V) now sits in the wire that joins the two boards |
| Fuses in the cables, Littelfuse 997 | 2, 10, 20 A | 1,000 A at 58 V |
| Main fuse on the board, Littelfuse 881, and on the battery, BF1 | 100 A | 1,500 A at 75 V, 2,000 A at 58 V |
| Fuses of the cell wires, Littelfuse 466, 0.5 A | | 50 A at 63 V. The thin wires behind them limit the current. **Expert** |

At the 1,200 A of the worst moment two values are tight: the 1,000 A of the cable fuses, and the tested 1,000 A of the limb fuses. Cable, plug and connector resistance bring the current at their places below that by estimate only.

## Remote stop

The stop button has two contacts that open. Each is wired in series with a socket of six pins at the back (GX12). Pins 1 and 2 belong to line A, 3 and 4 to line B, 5 and 6 give 24 V behind a 2 A fuse.

- Red bridge plug in: the button of the robot works alone.
- Hand button on 5 m of cable in: both buttons work. For all tests on the hoist.
- Receiver FORT VSC-006 in: its two relays are closed in normal work and open when its button is pressed, when the radio is lost or when its supply fails.
- Nothing in: both lines are open, the robot stops and cannot start.

The receiver measures about 150 x 81 x 64 mm and does not fit into the chest. It has no place on the robot yet.

## Order of work

1. One `drive_S` on a bench with a current-limited supply: supply rails, then switching without a motor, then current control on a coil.
2. Both stop lines and the temperature cut-off, before the first turn of a motor.
3. The power box without a battery, from a laboratory supply.
4. `drive_L`, `drive_F` and `drive_M` with heat measurements at rising current.
5. The hand board, then the battery.

A lithium battery of this size can burn and start fires, and 100 A at 50 V melts tools. This is work for people who have done it before.

## Faults found in the second look

| Fault | State |
|---|---|
| Countersunk screws cut into the 48 V layer of the L and F boards | Changed: flat low-head screws on straight holes, no copper pour within 0.6 mm of any screw hole, thinner posts in motor L |
| 40 A fuses in front of wire that carries 22 A, and fuse sizes that do not exist | Changed: 20 A fuses in the cables, real parts for 5 A and 10 A |
| Brake resistor stays on if its switch fails closed | Changed: fuse in its wire, battery cut off at 110 °C |
| Heat cut-off without a program not certain near 130 °C | Changed: 300 Ω instead of 1 kΩ at the stop input, now certain by 145 °C with standard sensors |
| 48 V copper 0.09 mm from other copper on the outer faces | Changed to 0.13 mm except at about 40 places. Coating required |
| Battery voltage always live in the ribbon and in the key wires | Changed: own wire with a 2 A fuse, ribbon free of it |
| Limb fuses run hot if every joint works hard at once | Changed: limit in the program, see point 10 |
| Hand cover and palm shell of a plastic that burns | Changed: V-0 grade, cover 1.6 mm |

## Faults found when every part had to be a product on sale

| Fault | State |
|---|---|
| Current shunts of motor M: 0.25 mOhm in size 2010 is made by nobody | Changed to 1 mOhm (Vishay WSLP2010) with an amplifier of gain 10. The program has a gain for each motor now. All tests repeated |
| 40 A fuses (Littelfuse 0456) are 12.5 mm long, the pads are for 10 mm | Changed to JDT JFC1032, and later to PROSEMI DHC45-40A with new pads, because JFC1032 breaks only 500 A at 72 V |
| Schottky diode and 68 uH coil that are not made in these cases, and a 690 Ohm resistor | Changed to SK1010C, a coil of 1.5 A and 698 Ohm. The 24 V supply gives 23.7 V now |
| Comparator LM393 is specified for 0 to 70 °C only | Changed to LM2903, same pins |
| Fuses of the cell wires were marked 125 V but are made for 63 V | Label corrected. The battery has 54.6 V at most |
| The schematics lacked eight capacitors and showed old values of six resistors that slow down the start of the supplies. In the battery circuit three unused cell inputs were drawn on the wrong cell. The boards were right | Schematics drawn again, both agree now |
| The parts list counted 20 finger and 12 palm sensor boards instead of 22 and 10, and left out the angle chip of the finger boards | Corrected |
