# Complete list

What the robot consists of, from the battery to the program that puts a cup away, and what state each thing is in.

**Simulated** means that it worked in calculation or simulation. Nothing in this list was built. "Expert" means that calculation cannot settle it.

## Body

| Thing | Where | State |
|---|---|---|
| Bones, links, rods, axles | `hardware/robot/source`, `humanoid.step`, `parts_list.csv` | Drawn. Every part has a calculated way into its place, in the hands pair by pair. Fits and tolerances: expert |
| Strength | `docs/strength.md`, `*.test.txt` | Calculated for thigh, shin with lid, upper arm, forearm, waist, hips, ankles, chest. One load at a time, no fatigue |
| Screws, pins, snap rings | `parts_list.csv`, lines `set_*` | Listed with grade and length. Torques are table values |
| Rubber stops | lines `stop_*` | Drawn, calculated |
| White covers, fabrics, suit | `hardware/robot/source`, `hardware/suit` | Drawn. Held by silicone and hook and loop tape, not calculated |
| Lifting eyes | `lift_eyes` | Calculated with a factor of 6.57 at 71 kg. At 79 kg this is 5.9 |

## Motors

| Thing | Pieces | State |
|---|---|---|
| L knee, F hip and waist, M, S, XS, W wrist | 2, 3, 11, 7, 3, 4 | Drawn with gears, bearings, magnets, sensors, board. Torque, heat and most gear stresses calculated |
| Finger motor, palm motor | 22, 10 | Drawn, calculated |
| Gear teeth of all joint motors at peak torque | | Calculated. Sun gears need a ground lead relief of 1 to 24 um. A gear maker has to confirm it |
| Copper wire of all eight motors | `hardware/joint_motors/magnet_wire.csv` | Diameter, length and fit in the slot calculated. S and XS have no place to spare. Never wound |

## Electronics

| Thing | State |
|---|---|
| 19 boards, order files, 5,982 parts of 161 products with order numbers | Drawn, no rule error, no open connection. Review: expert |
| Thick wires, thin wires, motor tails, fuses, plugs | `hardware/electronics/wiring`, every end named, products in the [shopping list](../hardware/shopping_list.csv) |
| Battery 13s2p, 468 Wh | Drawn. Burst membrane not chosen. Expert |
| Computer | Jetson T5000 on the carrier board AVerMedia D333, 120 x 120 mm, 12 to 36 V, four CAN-FD, USB 3. The chest and its back lid are drawn for this board. Sockets and holes come from the picture in the data sheet |
| Cameras in the palms | In the parts list. No wire and no program uses them |
| Motion sensor, cameras, fans, key, buttons, charging socket | Chosen with order names |
| Stop button without a cable | **Not in the design** |

## Programs

| Thing | Folder | State |
|---|---|---|
| Joint drive, hand, power box | `firmware` | Tests pass against simulated hardware |
| Fast program on the computer | `computer/link_socketcan.c` | Tests pass against sockets in place of the four data lines |
| Standing, walking, cup, plate | `computer/brain.py`, `run.py` | Whole robot simulated with the real programs, at the weight of the drawn parts |
| Cameras | `computer/camera.py`, `tools/lens.py` | Simulated with rendered pictures, few runs |
| First set-up of all motors | `computer/set_up.py` | Simulated: 30 joints, 26 zeros, 32 hand motors |
| Writing the chips, printing the markers | `tools` | Commands printed and checked, never sent to a chip |

## Everything to buy or make

[hardware/shopping_list.csv](../hardware/shopping_list.csv): 803 lines with number of pieces, maker, part number, shop and state. How to read it: [shopping.md](shopping.md).

## Bought once

Hoist with rope for 250 kg, charger 54.6 V 5 A, laboratory supply, ST-LINK/V3, chess board for the cameras, printed markers. Full tool list in the [assembly manual](assembly_manual.md).
