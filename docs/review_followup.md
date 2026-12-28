# After the safety review

[safety_review.md](safety_review.md) (Korean) was written on version 1f2e of the robot by a reviewer (an AI model, like the designer) who had not worked on the design. This is what changed since. All factors are calculated, nothing was tested on real parts.

| Point of the review | State |
|---|---|
| 1 Battery, fuses, emergency stop, wiring | **Partly.** Battery pack (39 cells, 0.70 kWh), power box, computer and stop button now have a place, mounts and lids in the chest. Protection circuit, fuses and wiring are not designed |
| 2 No brakes, the robot falls without power | **Open.** Needs winding shorts, hip and knee brakes, a tether |
| 3 End stops | **Partly.** Rubber stops at waist, hip, knee and elbow. They do not hold a hit at full speed: the knee stands about 3.7 of 15.7 rad/s. Software must slow the joints before their limits. No room for stops at hip yaw, ankle, shoulder, neck |
| 4 Wrist motor end stops | Fixed: urethane on both ends |
| 5 Foot frame | Fixed: factor 0.77 to 1.71 |
| 6 Balls that do not fit their rods | Fixed with loading slots |
| 7 Wrist bolts press on a bearing | Fixed: M2.5x5 |
| 8 Ball nut without return path | Fixed: path drawn, bearings as a DB pair |
| 9 Gear teeth of M, S, XS at peak torque | **Open.** Until checked: M 76, S 24, XS 3.7 Nm |
| 10 Waist without a current limit | Parts now reach their targets at 516 Nm, see [strength.md](strength.md). The waist bearing may not: keep a fixed limit of 140 Nm at the motor |
| 11 Frames drawn solid | **Partly.** The chest is a hollow metal skeleton with 2 mm walls, 4.2 kg. Pelvis, abdomen and the leg and arm frames still need real walls |
| 12 Hip output bolts | Fixed in the robot. The drawing of motor F still lacks the four pin holes |
| 13 Sharp inner corners (found later, not in the review) | **Partly.** Waist cross: rounded and thickened, factor 1.41 with no point above yield away from bolts (it was 571 points). The factor of 1.55 given before was too good. Other parts still have small spots, see [strength.md](strength.md) |
| 14 Motor L: drive board not fastened (found in a check of the eight motors) | Changed: four posts with M2.5 screws, a 0.5 mm insulating sheet under the switches, 1.4 mm from the board edge to bare metal |
| 15 Motor L: angle magnet not held | Changed: 6 x 2.5 mm magnet in a closed steel holder, pressed and bonded into the shaft, with a plug |
| 16 Motor L and the hand motors: a hot winding can go unseen | **Partly.** Three cut-off sensors in series, one on each phase, in L, palm and finger. The circuit that must react to them does not exist yet |
| 17 Wrist motor W: no stop when the rod moves out | Changed: washer, rubber sleeve and nut on top of the screw. They touch 0.35 mm past the limit, the screw would leave the balls at about 5 mm. Screw neck at 1,500 N: factor 6.95. The rubber can take about the 0.6 J of the rotor at full speed, the mass of the hand is not in that number |
| 18 Power terminals of L, F, M, S, XS | **Partly.** Plus and minus are marked, a key on L blocks swapped terminals, plastics near them must be V-0. F, M, S, XS have soldered wires, so only the mark and the keyed connector guard against a swap. No fuses yet |
| 19 Battery pack (this and the next points come from a check of the new chest) | **Open, being changed.** 0.8 mm between facing cell ends and 0.05 mm to the case leave no room for connecting strips and insulation, and there is no vent |
| 20 Heat in the chest | **Open, being changed.** No fan and no outside vent. A computer at full power would heat the chest beyond what the battery may take |
| 21 Emergency stop button | **Open, being changed.** On the upper back, 54 mm from the forearm when an arm folds behind the back. A hand on the button could be crushed. A wireless stop is needed as well |
| 22 No lifting eyes on a 71 kg robot | **Open, being changed.** Without a hoist it falls when the power goes |
| 23 Covers marked V-0 | **Open, being changed.** The named materials are plain PA12 or ABS, which are normally not V-0 |
| 24 Battery mount and plug | **Open, being changed.** Two plastic ears hold 3.1 kg, the contacts on the pack are exposed, the plug is rated 100 A behind a 150 A fuse |

**So: do not build it.** Anyone who wants to must have the design checked by a qualified engineer first.
