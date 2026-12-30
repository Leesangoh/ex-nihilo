# Safety and manufacturing review of the humanoid and wrist motor W

> This is the first review, of 26 December 2026. It describes the design **before** the repairs. What was done about each point is in [review_followup.md](review_followup.md). The present weights and strengths are in [strength.md](strength.md).

- Date 2026-12-26. Subject: robot version 1798292595-1f2e, motor W 1cd454dc, motors F, M, S, XS and L.
- Calculated again from the dimensions in the drawing files, separately from the designer. The design files were not changed.
- Nothing was built or measured. All figures below are calculated too.
- Ratio means allowed value divided by load. Below 1 the part does not hold.
- [confirmed] means calculated from dimensions. [suspected] means an assumption is involved and more work is needed.

## Verdict

These files must not be released as a design that can be built as it is. They can be released if they say at the top that this is a concept before manufacture and must not be built. To release them as a design that can be built, points 1 to 12 below have to be fixed first.

## Must be fixed

### 1. Battery, fuses, emergency stop and wiring are not in the design [confirmed]
- All part files were searched. The battery is only 4.5 kg added to the mass of the chest. It has no shape, place, mounting or protection circuit.
- Fuses, main breaker, emergency stop button, braking resistor and wire harness have no parts either. They are only mentioned in actuators_family.json and actuator_L.json.
- The motor drive boards are outlines only. The wrist and sensor boards say "to be designed". There is no circuit diagram and no control program.
- The two knee motors alone draw 190 A at 48 V at full power, about 9 kW. The only fuse value is 60 A for one knee motor, whose peak current is 95 A.
- Fix: add battery box and protection circuit, main fuse, a fuse per motor, an emergency stop in reach and a braking resistor, as parts and as circuits.

### 2. When the power goes, all joints go loose and the robot falls [confirmed]
- There is no brake. holds_when_power_is_off is false in the data of every motor.
- With power but no signal, the board is said to short the windings so that the robot sinks slowly. With the battery gone this does not work either.
- A fall from standing releases about 565 J. As a rod of 1.65 m the head meets the floor at about 7 m/s.
- An arm held out falls in about 0.4 s and the hand reaches about 3.8 m/s. With 5 kg in the hand it is about the same.
- Fix: say at the very top that the robot must not be switched on without a tether from the ceiling. Add a circuit with normally closed contacts that shorts the windings without power, and consider brakes at least at hips and knees.

### 3. The end stops of the joints cannot take the impact [confirmed, the gear twist of 0.5 degrees is an assumption of the original file]
Case: the joint meets its stop at top speed. Calculated again with the formula of the design file. F, M, S and XS agree with the file. The file has no value for L.

| Motor | Impact torque Nm | Times the 3 s peak torque | Torque at which a part starts to bend, Nm |
|---|---|---|---|
| L knee | 1,794 | 6.0 | 405 (knee_crank) |
| F hip pitch | 1,495 | 7.1 | 307 (hip_link) |
| M elbow | 1,153 | 7.3 | 207 (elbow_lever) |
| S | 355 | 7.4 | not calculated |
| XS | 68 | 6.2 | not calculated |

- The design file says that rubber stops are needed on the limbs (F 45.7 J, M 36.4 J). The parts list of the robot has none.
- The stops inside the motors are 150 degrees apart. Hip roll (38), hip twist (55), ankle roll (40) and waist roll (40) allow much less. When control is lost, frames, rods and cranks hit each other before the motor stop is reached.
- Fix: draw rubber stops just outside the allowed angle of every joint and test the strength with that impact.

### 4. The screw rod of motor W has no end stop [confirmed, the impact force is suspected because the stiffness is assumed]
- Lower end: at the end of the range the bottom of the piston is 0.45 mm above the floor of the guide. Metal meets metal.
- Upper end: 1.7 mm further the piston touches the wiper, 2.6 mm further the turning lock nut and rotor. The screw can wedge and jam.
- Seen from the rod, the rotor of one motor weighs 46.6 kg. At the full speed of 160 mm/s the impact is about 4.9 kN (stiffness assumed 20 kN/mm).
- That is 3.4 times the 1,437 N allowed for the ball screw, and above the axial limit of one 71801 bearing, about 2.9 kN. The balls leave dents or the screw jams.
- To stay within the limits, contact speed must be about 46 mm/s or less.
- Fix: urethane stops at both ends, and at the top the fixed housing must be touched first.

### 5. The foot frame does not hold the peak force of the ankle motor [confirmed]
- The 6 mm plate has a 20 x 44 mm hole. At y -46 only 28 mm of width remain. There is no strength test for it.
- Bending stress when standing on the front end (105 mm from the ankle), against the yield of 7075 at 503 MPa:

| Ankle torque Nm | Stress MPa | Ratio |
|---|---|---|
| 83 (static peak in walking pose) | 278 | 1.81 |
| 125 (design target) | 418 | 1.20 |
| 158 (motor peak) | 528 | 0.95 |

- Standing on the shoe 150 mm in front gives 0.98 at 125 Nm and 0.77 at 158 Nm. Stress concentration at the corners of the hole is left out.
- The cast 6061 that the file allows is weaker still.
- Fix: without the hole and with 8 mm thickness the ratio is 2.3 to 2.9 at 158 Nm.

### 6. The balls cannot be fitted into the one piece rods [confirmed]
- The hollow seat around the ball is cut straight into the steel rod. The opening is smaller than the ball, so it cannot be pressed in.

| Part | Ball mm | Opening mm | Missing mm |
|---|---|---|---|
| wr_rod upper / lower | 7 / 10 | 6.32 / 9.54 | 0.68 / 0.46 |
| ank_link_p both ends | 12 | 10.81 | 1.19 |
| ank_link_r | 14 / 10 | 13.00 / 8.88 | 1.00 / 1.12 |
| ank_rod_p lower | 13 | 11.73 | 1.27 |
| ank_rod_r upper | 10 | 9.17 | 0.83 |

- Forced in, the eye breaks or becomes loose and the rod comes off. If an ankle rod comes off the robot falls at once.
- The file says "PTFE lined", but there is no liner, no outer ring and no part number of a bearing that can be bought.
- Fix: press in bought spherical bearings with an outer ring and make the eyes larger. Their walls get thinner, so test again (now 1.51 to 1.96, wr_rod 1.69).

### 7. The wrist screws press on a bearing of motor W [confirmed]
- The eight M2.5x6 of set_wr_w go 3.6 mm into the motor. Its floor is 3.5 mm thick with the outer ring of the 71801 right behind it. W.json allows 3.4 mm.
- The ends meet the bearing before the screws are tight. The motor stays loose and the bearing is damaged.
- Fix: M2.5x5. 2.6 mm of thread are enough for the load.

### 8. The ball nut of motor W does not turn if made as drawn [confirmed]
- There are two return holes (z 5 and 8.9) but nothing joins them. The thread is drawn as rings without a helix (marked rough in the file).
- The 71801 bearings are only called a "pair". To take 870 N in both directions they must be back to back (DB) or face to face (DF). In tandem (DT) one direction is not held.
- Fix: draw the helix, the ball return and the order of filling, and state the bearing arrangement and preload. For a 6x1 ball screw a bought nut is the safer choice.

### 9. The stage 2 teeth of M, S and XS probably exceed their limit at peak torque [suspected]
- The contact stress in the files agrees with this calculation: M 1,495 against 1,500 in the file, XS 1,429 against 1,500 (at 11 Nm), F 1,407 against 1,427, L 1,467 MPa. The limit is 1,500 MPa.
- So M and XS have a ratio of 1.00 even by the file. It assumes that the load is spread evenly over the tooth width.
- In reality the thin sun gear twists and the load gathers at one end. With twist alone:

| Gear | Width by diameter | Load factor | Contact stress MPa | Torque for 1,500 MPa, Nm |
|---|---|---|---|---|
| M stage 2 | 2.0 | 2.1 | 2,159 | 76 (peak 158) |
| S stage 2 | 2.4 | 2.2 | 2,131 | 24 (peak 48) |
| XS stage 2 | 3.8 | 3.3 | 2,599 | 3.7 (peak 11) |
| F stage 2 | 0.41 | 1.06 | 1,452 | no problem |
| L stage 2 | 0.67 | 1.15 | 1,571 | 274 (peak 300) |

- For rare loads the limit can be taken as about 2,400 MPa, so M and S may not break at once. XS exceeds that too.
- The file wants the module 0.25 gears of XS ground after heat treatment. It is hard to find a shop that grinds internal gears of this size.
- Fix: add crowning to the drawing and calculate the gears properly (ISO 6336). Until then state M 76, S 24 and XS 3.7 Nm as the maximum.

### 10. Waist pitch breaks without a software limit [confirmed]
- With the waist 20 degrees back the lever ratio is 2.458. With 210 Nm from motor F the joint sees 516 Nm. At 60 degrees it is 465 Nm.
- Rod and cross were tested at 300 Nm only. At 20 degrees back the rod carries 12.9 kN or more, and the ratio of the waist cross falls from 1.54 to about 0.9.
- Fix: make it hold the motor peak at every angle, or put a current limit into the drive board that cannot be changed.

### 11. The large frames are drawn as solid blocks [confirmed]
- Weight in 7075 from the outline (before motor spaces are cut) against the weight in the file:

| Part | Outline kg | File kg |
|---|---|---|
| torso | 40.7 | 7.8 (with 6.5 for battery and computer) |
| thigh | 12.6 | 0.65 |
| shin | 6.6 | 0.9 |
| upper_arm | 3.6 | 0.26 |
| forearm | 0.62 (only below z 987, without the drive space) | 0.17 |

- Machined like this the robot is much heavier than 69.4 kg, and the torques no longer fit. The forearm ratio of 17 also comes from the solid shape.
- The chest is to be machined from 7075-T6 and welded. 7075 cracks and weakens when welded and does not suit welded structures.
- Between z 236 and 358 only two posts of the shin remain, and the wall beside the motor gets as thin as 0 to 0.9 mm. That cannot be machined.
- Fix: hollow them with true wall thickness and calculate weight and strength again.

### 12. The output screws of hip pitch have no dowels [confirmed]
- set_f_hip is six M5 that pass the torque by friction alone. At a friction of 0.15 that is 223 Nm, 1.06 times the 210 Nm. At 0.12 it is 179 Nm, 0.85 times.
- The screws do not shear at once (103 MPa when slipping). But slipping at every step loosens them, and the whole leg hangs on them.
- Fix: four 3 mm dowels as on the other motors, or all ten screws. State the tightening torque.

## To state before release

1. **Hot surfaces** [confirmed]: the continuous torques assume a case at 60 °C. Bare metal can burn skin from 51 °C at 1 minute and 48 °C at 10 minutes of contact (CENELEC Guide 29, https://boss.cenelec.eu/media/Guides/CLC/29_cenelecguide29.pdf). At 90 Nm the knee motor L reaches about 64 °C with the thigh as heat sink and about 162 °C alone. cad_links.json has this value under continuous_60C_case. About 83 Nm keep it at 60 °C.
2. **Material of the white shin plate** [confirmed]: shin_plate is PLA, which softens near 60 °C, with a 60 °C motor right behind it. White plates and cloth have no flame class.
3. **Heat of wrist motor W** [suspected]: 3.5 W each are assumed to leave through the forearm. The motors sit in a turning frame with 0.5 to 0.6 mm of air around it. By estimate they are 13 to 27 °C hotter than the outside. The continuous force at 60 °C is then 157 to 186 N, not 204 N.
4. **Places that catch fingers** [confirmed]: cuff and hand mount are 27 mm apart and come to about 8 mm at 60 degrees. At the wrist peak of 22.9 Nm they squeeze with about 1,040 N. The rods and cranks of knee (14.7 kN), elbow (11.2 kN) and ankle (7 kN) are covered by thin TPU cloth only, which does not keep fingers out. They need hard covers and warnings.
5. **The wrist does not stop at 11 Nm** [confirmed]: both motors at 870 N give 22.9 Nm at 0 degrees. The 11 Nm in cad_links.json are a software limit.
6. **Sensor faults and overheating** [confirmed]: every joint has a sensor at the motor and one at the output, so a mismatch can be found. Nothing says how the robot then stops. The 130 °C PTC cuts the drive, and it must be decided whether the joint then sinks or goes loose.
7. **Old data is mixed in** [confirmed]: actuators_family.json lists S for the elbow and XS for wrist pitch. The design has M and W. The rotor inertia of the wrist differs between the two w.json files (8.78e-7 and 1.18e-6).
8. **Water** [confirmed]: it is meant for a kitchen but has no waterproof part. There are 48 V boards in the wrist.
9. **Pressure in the bushes** [confirmed]: at peak force elbow 133, knee 122 and ankle link 115 MPa. That is close to the usual limit of PTFE bushes at very slow motion (about 140 MPa, not checked against data of a maker). There is no life calculation.
10. **Pins carry the load at the cranks and M outputs** [confirmed]: the two M6 of the knee crank hold 127 Nm by friction (0.42 of 300 Nm). The four or six output screws of motor M hold 0.49 to 0.73. It must say that these joints may never be assembled without their pins.

### On the strength tests
- The stored results were opened and the ratios read again. All 30 in the robot folder exceed their own targets. The lowest are elbow_lever 1.31, knee_crank 1.35, elbow_rod 1.39, knee_rod 1.41, hip_link 1.46.
- Many targets are 1.3. That is low for a machine that moves beside people. Impact, falls and fatigue are not included. The leg tests use 900 N, 1.3 times the body weight.
- Important parts without a test: foot_frame, shin, thigh, pelvis, torso, upper_arm, shoulder_neck, knee and elbow axles, all pins and screws, rotor W.
- Knee rod and long ankle rod were tested in tension only. They are pushed as well, the ankle rod most when standing on the toes. Calculated buckling ratios: knee rod 1.69, ankle rod 1.9 to 2.7. The ankle rod is bent, with about 510 to 560 MPa in the middle (ratio about 2).
- The test of the wrist frame (wr_carrier) shares the load evenly, 580 N on each of three long screws. From their positions the front one carries about 1,210 N and the others 266 N each. The 1.60 has to be found again.
- The tests of cuff, rod, cross and hand mount of the wrist are only in the working folder (cad-wr). The +60 degree test of the hand mount was run with the earlier material (titanium). The tests for pushing the rod and for the forearm have no result file.
- The housing test of W covers only 870 N upwards. Impact and the opposite direction are missing.

## Checked and found good

| Item | This calculation | File | Limit | Ratio |
|---|---|---|---|---|
| W ball contact pressure, 870 N | 3,384 MPa | 3,384 | 4,000 | 1.65 by force |
| W with half of the balls loaded | 4,263 MPa | none | 4,000 | 0.94, precision matters |
| W stress at the screw root | 39 MPa | 41 | 1,700 | over 40 |
| W pin hole at the end of the rod | mean 169, test 440 MPa | ratio 3.86 | 1,700 | 3.86 |
| Buckling of the wrist rod | 6.6 kN | 7.6 | 0.87 kN load | 7.6 |
| Wrist rod pin 5 mm | 384 MPa | 2.9 | 1,080 | 2.8 |
| Upper wrist pin 4 mm / axle pin 5 mm | 228 / 231 MPa | none | 1,080 | 4.7 / 4.7 |
| W bearing 71801, static load | 870 N | none | about 2.9 kN | 3.4 |
| W thread of the bearing clamp ring | 10 MPa | none | about 300 | over 30 |
| W magnet glue, 9,587 rpm | 0.09 MPa | none | about 10 | over 100 |
| W winding temperature rise, 3 s / 10 s | 25 to 40 / 70 °C | 40 / 70 | 70 | 1.0 or more |
| Buckling of the waist rod | 71.7 kN | none | 9.8 kN load | 7.3 |
| Buckling of the elbow rod | 44.9 kN | none | 11.2 kN load | 4.0 |
| Friction of motor mounting screws F / M / L | 442 / 218 / 586 Nm | none | 210 / 158 / 300 | 2.1 / 1.4 / 2.0 |
| Bending of gears F, L | 365 / 382 MPa | 375 / none | 500 | 1.4 / 1.3 |

- The rating C0 of 1,120 N for the 71801 comes from data of the maker (https://www.kugellager-express.de/Informationen/Datenblaetter/B71801-E-T-P4S-UL-EN.pdf). The axial factor of 0.38 is general knowledge.
- The peak loss of W is 40 W from resistance and current in the file, which states 65 W. The file is on the safe side. The two formulas should be brought together.
- The assembly order of W works: bearings and rotor, clamp ring, stator, lid. The magnets pass the hole of the ring (7.25 mm).
- The other output screws that were checked (F, M and S at the hip, XS) stay within the length allowed by the motor. M has only 0.2 mm to spare.
- No part is without a material.
- With shorted windings motor L brakes with up to about 309 Nm, so a squatting knee (about 79 Nm) sinks slowly.

## Could not be checked

1. The complete solid model of the robot could not be opened. Gaps and wall thickness were read from the dimensions in the text files, and collisions were not checked on screen.
2. Access for tools was looked at for the wrist and part of the leg only, not screw by screw.
3. Load ratings and impact capacity of the crossed roller bearings are taken from the files. The M bearing of hip roll has 189 against 173 Nm, a margin of 1.09.
4. The load factor of the gears is an estimate with the twist of the sun gear only. Tilt of the planets and machining errors are left out.
5. Fatigue life, vibration, landing impact when walking and strength of the hand parts were not calculated. By the design file the tooth contact stress of the finger motor is 1,990 MPa at peak torque, above 1,500, marked "rarely only".
6. Whether a 4.5 kg battery and the computer fit into the chest is unknown. Their places are not drawn.
7. It was not found which part touches first when each joint passes its allowed angle.
