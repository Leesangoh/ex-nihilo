# After the safety review

[safety_review.md](safety_review.md) (Korean) was written on version 1f2e of the robot by a reviewer (an AI model, like the designer) who had not worked on the design. This is what changed since, in version 16c1. All factors are calculated, nothing was tested on real parts.

| Point of the review | State |
|---|---|
| 1 Battery, fuses, emergency stop, wiring | **Open.** Not designed |
| 2 No brakes, the robot falls without power | **Open.** Needs winding shorts, hip and knee brakes, a tether |
| 3 End stops | **Partly.** Rubber stops at waist, hip, knee and elbow. They do not hold a hit at full speed: the knee stands about 3.7 of 15.7 rad/s. Software must slow the joints before their limits. No room for stops at hip yaw, ankle, shoulder, neck |
| 4 Wrist motor end stops | Fixed: urethane on both ends |
| 5 Foot frame | Fixed: factor 0.77 to 1.71 |
| 6 Balls that do not fit their rods | Fixed with loading slots |
| 7 Wrist bolts press on a bearing | Fixed: M2.5x5 |
| 8 Ball nut without return path | Fixed: path drawn, bearings as a DB pair |
| 9 Gear teeth of M, S, XS at peak torque | **Open.** Until checked: M 76, S 24, XS 3.7 Nm |
| 10 Waist without a current limit | Parts were changed for 516 Nm, but see 13. The waist bearing may not: keep a fixed limit of 140 Nm at the motor |
| 11 Frames drawn solid | **Open.** They need real wall thickness, then new mass and strength |
| 12 Hip output bolts | Fixed in the robot. The drawing of motor F still lacks the four pin holes |
| 13 Sharp inner corners (found later, not in the review) | **Open.** The strength factors leave out sharp inner corners and the rims of bolts and loads, because a linear calculation gives no usable stress there. In the waist cross, `waist_cross_516`, stress along three such corners about 30 mm from any bolt is above the yield strength of 1,600 MPa in a strip up to several mm long, although the reported factor is 1.55. These corners need a radius, then a new test. Smaller spots of the same kind are in `hip_link_pitch` and `elbow_crank_158` |
| 14 Motor L: drive board not fastened (found in a check of the eight motors) | Changed: four posts with M2.5 screws, a 0.5 mm insulating sheet under the switches, 1.4 mm from the board edge to bare metal |
| 15 Motor L: angle magnet not held | Changed: 6 x 2.5 mm magnet in a closed steel holder, pressed and bonded into the shaft, with a plug |
| 16 Motor L and the hand motors: a hot winding can go unseen | **Partly.** Three cut-off sensors in series, one on each phase, in L, palm and finger. The circuit that must react to them does not exist yet |
| 17 Wrist motor W: no stop when the rod moves out | Changed: washer, rubber sleeve and nut on top of the screw. They touch 0.35 mm past the limit, the screw would leave the balls at about 5 mm. Screw neck at 1,500 N: factor 6.95. The rubber can take about the 0.6 J of the rotor at full speed, the mass of the hand is not in that number |
| 18 Power terminals of L, F, M, S, XS | **Partly.** Plus and minus are marked, a key on L blocks swapped terminals, plastics near them must be V-0. F, M, S, XS have soldered wires, so only the mark and the keyed connector guard against a swap. No fuses yet |

**So: do not build it.** Anyone who wants to must have the design checked by a qualified engineer first.
