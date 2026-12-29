# After the safety review

[safety_review.md](safety_review.md) (Korean) was written on version 1f2e of the robot by a reviewer (an AI model, like the designer) who had not worked on the design. This is what changed since. All factors are calculated, nothing was tested on real parts.

| Point of the review | State |
|---|---|
| 1 Battery, fuses, emergency stop, wiring | **Designed, not built.** Battery protection, main switch, one fuse per branch, pre-charge, brake resistor and a stop with two hardware timers: circuits, layouts, simulation, see [electronics.md](electronics.md). The wiring has a list with lengths, sizes and voltage drop. The settings of the battery chip are not written |
| 2 No brakes, the robot falls without power | **Open, and shorting the windings does not solve it.** In simulation the chest hits the ground at 3.0 to 5.3 m/s without power and no slower with shorted windings. The stop now lets the robot sit down first, which gives 2.4 to 3.4 m/s. That is still a fall. Every test needs a tether from the ceiling |
| 3 End stops | **Partly.** Rubber stops at waist, hip, knee and elbow. They do not hold a hit at full speed: the knee stands about 3.7 of 15.7 rad/s. The drive program slows each joint before its limits, tested in simulation. No room for stops at hip yaw, ankle, shoulder, neck |
| 4 Wrist motor end stops | Fixed: urethane on both ends |
| 5 Foot frame | Fixed: factor 0.77 to 1.71 |
| 6 Balls that do not fit their rods | Fixed with loading slots |
| 7 Wrist bolts press on a bearing | Fixed: M2.5x5 |
| 8 Ball nut without return path | Fixed: path drawn, bearings as a DB pair |
| 9 Gear teeth of M, S, XS at peak torque | **Open.** Until checked: M 76, S 24, XS 3.7 Nm |
| 10 Waist without a current limit | Parts reach their targets at 516 Nm, see [strength.md](strength.md). The waist bearing may not: the drive program holds the waist at 140 Nm. Tested against a simulated motor only |
| 11 Frames drawn solid | **Partly.** The chest is a hollow metal skeleton with 2 mm walls, 4.2 kg. Pelvis, abdomen and the leg and arm frames still need real walls |
| 12 Hip output bolts | Fixed in the robot. The drawing of motor F still lacks the four pin holes |
| 13 Sharp inner corners (found later, not in the review) | **Partly.** Waist cross: rounded and thickened, factor 1.41 with no point above yield away from bolts (it was 571 points). The factor of 1.55 given before was too good. Other parts still have small spots, see [strength.md](strength.md) |
| 14 Motor L: drive board not fastened (found in a check of the eight motors) | Changed: four posts with M2.5 screws, a 0.5 mm insulating sheet under the switches, 1.4 mm from the board edge to bare metal |
| 15 Motor L: angle magnet not held | Changed: 6 x 2.5 mm magnet in a closed steel holder, pressed and bonded into the shaft, with a plug |
| 16 Motor L and the hand motors: a hot winding can go unseen | **Partly.** In the joint drives three cut-off sensors in series, one per phase, sit in one of the two stop lines and switch the drive off without a program, at 145 °C at the latest. **The hand board has no input for the sensors of the hand motors.** Its program would have to estimate the heat from the current, or the board needs a change |
| 17 Wrist motor W: no stop when the rod moves out | Changed: washer, rubber sleeve and nut on top of the screw. They touch 0.35 mm past the limit, the screw would leave the balls at about 5 mm. Screw neck at 1,500 N: factor 6.95. The rubber can take about the 0.6 J of the rotor at full speed, the mass of the hand is not in that number |
| 18 Power terminals of L, F, M, S, XS | **Partly.** Plus and minus are marked, a key on L blocks swapped terminals, plastics near them must be V-0. F, M, S, XS have soldered wires, so only the mark and the keyed connector guard against a swap. Each limb has a 40 A fuse and a 20 A fuse where its wire gets thinner |
| 19 Battery pack (this and the next points come from a check of the new chest) | Changed: 26 cells instead of 39. At least 3.2 mm from cell ends to the case, 4 mm between facing ends, insulating sheets, V-0 holders, a sealed vent duct to the back. The connecting strips are not drawn |
| 20 Heat in the chest | **Partly.** Two 50 mm fans, a heat sink and a closed duct, away from the battery. About 63 W at 35 °C by estimate, so the computer must be set to 60 W. The power box switches the fans off when the battery reports a fault, because its vent is near an air intake |
| 21 Emergency stop button | **Partly.** Moved to the middle of the upper back with a guard ring. The forearm stays about 111 mm away, but the hand of the robot still gets to about 65 mm. Needs a software limit for the arms and a wireless stop |
| 22 No lifting eyes on a 71 kg robot | Changed: two M8 eyes on solid posts. One alone carries the robot at 30 degrees with a factor of 5.99 |
| 23 Covers marked V-0 | **Partly.** A V-0 grade is named now. It is rated from 1.5 mm, and the chest plates thin to about 1.3 mm, the shoulder plates to 0.8 mm in places |
| 24 Battery mount and plug | Changed: a metal bar holds the pack at 50 g forward with a factor of 2.58, recessed contacts on the pack, 120 A plug behind a 100 A fuse. The plug is an assumed part |

**So: do not build it.** Anyone who wants to must have the design checked by a qualified engineer first.
