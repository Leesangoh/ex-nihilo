# Assembly manual

From loose parts to the first step. Read it once to the end before you start.

> **Nobody has built this robot.** The order below was found by calculation: a program takes the finished 3D model apart and looks for a way out for every part ([tools/assembly_check.py](../tools/assembly_check.py)). Whether hands and tools fit, whether the parts come out as drawn and whether the motors give what was calculated can only be found on the bench. Every place where the drawing cannot give the answer is marked **EXPERT**. At these places a person of that trade has to look and decide before you go on.

Contents: [0 People, room, tools](#0-people-room-tools) | [1 Parts](#1-get-the-parts) | [2 Boards](#2-boards) | [3 Motors](#3-motors) | [4 Hands](#4-hands) | [5 Lower body](#5-lower-body) | [6 Chest and waist](#6-chest-waist-and-neck) | [7 Arms](#7-arms) | [8 Wiring](#8-wiring) | [9 Battery](#9-battery) | [10 Covers](#10-covers) | [11 First power](#11-first-power) | [12 Set-up](#12-teach-every-motor) | [13 First steps](#13-first-steps) | [14 Dishes](#14-dishes)

## 0 People, room, tools

You need at least two people. For the steps marked EXPERT you need:

| Trade | For |
|---|---|
| Mechanical engineer | reviews every load-carrying part and its strength figures before anything is ordered, checks the machined parts, approves the first standing |
| Electronics engineer | reviews all 19 boards before they are ordered, brings up the first board of each kind |
| Battery specialist | builds and tests the pack |
| Motor winder | winds and impregnates the stators, bonds the magnets |
| Safety engineer | judges the emergency stop and the test area |

Room: a hoist or ceiling point rated for 250 kg over a clear area of 3 x 3 m with soft mats, a fence or marked line at 2 m, a fire blanket, a metal box with sand outside for a hot battery, no pacemakers near the magnets.

Tools: hex keys 1.5 to 6 mm with long arms, torque screwdriver 0.2 to 3 Nm, torque wrench 2 to 25 Nm, arbor press, bearing press rings, dial gauge, calliper, feeler gauges, angle gauge (0.1 degree), soldering station, crimp tools for 10 mm2 lugs and for GH1.25, laboratory supply 0 to 60 V, 0 to 10 A with current limit, oscilloscope, multimeter, insulation tester, milliohm meter, ST-LINK/V3 programmer, spot welder for nickel, thermal camera.

Consumables: thread lock medium (blue), bearing grease, gear grease, retaining compound for bearings, magnet epoxy, thermal paste and 0.5 mm insulating heat sheet, conformal coating, neutral-cure silicone, hook and loop tape.

### Screws

Clean the threads and put a drop of thread lock on every screw into metal. Starting values for the torque, from common tables:

| Screw | into steel or titanium | into aluminium or magnesium |
|---|---|---|
| M2.5 | 1.0 Nm | 0.7 Nm |
| M3 | 1.9 Nm | 1.3 Nm |
| M4 | 4.4 Nm | 3.0 Nm |
| M5 | 9.0 Nm | 6.0 Nm |
| M6 | 15 Nm | 10 Nm |

Tighten in a cross, first to half, then to the full value. Mark each finished head with a paint line.

**EXPERT, mechanical:** these values were not calculated for each joint. Threads in the printed Scalmalloy parts and in the magnesium forearm need steel thread inserts or a pull-out test on a sample.

## 1 Get the parts

| List | What is in it |
|---|---|
| [hardware/robot/parts_list.csv](../hardware/robot/parts_list.csv) | every part of the robot, how it is made, its material, order names of bought parts |
| [hardware/hand/parts_list.csv](../hardware/hand/parts_list.csv) | one hand |
| `hardware/joint_motors/parts_list_F.csv`, `_M`, `_S`, `_XS`, [hardware/motor_L/parts_list.csv](../hardware/motor_L/parts_list.csv) | the motors |
| [hardware/hand_motors/parts_list.csv](../hardware/hand_motors/parts_list.csv) | the motors of the hands |
| [hardware/electronics/fab/parts_whole_robot.csv](../hardware/electronics/fab/parts_whole_robot.csv) | all electronic parts |
| [hardware/electronics/wiring/harness.csv](../hardware/electronics/wiring/harness.csv), [signals.csv](../hardware/electronics/wiring/signals.csv) | every wire with both ends, length and kind |
| [docs/complete_list.md](complete_list.md) | all of it on one page, with what is missing |

Shapes come from the STEP files. The names in this manual are the names in the lists.

1. Order one leg, one arm and one motor of each size first. Do not order the rest before chapter 12 worked with them.
2. Metal-printed parts (chest, thigh, shin, calf cover): print, relieve stress, take off the supports, blow out all powder. Then machine the bearing seats, motor seats and threads. The drawing gives nominal sizes.
3. Measure every bearing seat, pin and motor seat and write it down. **EXPERT, mechanical:** chooses the fits. The model has nominal sizes and no tolerance drawing yet.
4. Try every part of the leg dry, without glue and thread lock, once.

## 2 Boards

1. **EXPERT, electronics:** review of all 19 boards. Nothing was ever ordered or powered.
2. Order the boards from `hardware/electronics/fab/<board>/` (Gerber, drill, positions, parts). The switch board needs 2 oz copper.
3. First inspection under a microscope. Measure 48 V against ground and against the housing pads before any power: more than 10 kOhm.
4. First power on the bench: laboratory supply, current limit 0.1 A. Check 5 V and 3.3 V. Then write the program:

```
cd firmware && make headers chips
python tools/flash.py joint 17      # the number of the joint, table in chapter 12
python tools/flash.py hand right 2  # block 0 to 3 of a hand
python tools/flash.py box           # power box
```

5. Write the number on the board with a pen. A drive with a wrong number moves the wrong joint.
6. Test both stop lines of each board: pull each one alone to ground. The gate supply must go away both times.
7. Coat the boards with conformal coating, with the connectors and the angle chips masked. This is not optional, some 48 V gaps are too small without it.

| Board | Pieces | Goes into |
|---|---|---|
| drive_L 2, drive_F 3, drive_M 11, drive_S 7, drive_XS 3 | 26 | the back of each joint motor |
| sense_out_F 3, sense_out_M 11, sense_out_S 7 | 21 | at the output of the same motor |
| drive_W 4, sense_wrist_motor 4, sense_wrist_rods 2 | 10 | forearms |
| hand_drive 2, sense_palm 10, sense_finger 22, sense_palm_angle 10 | 44 | hands |
| power_supply, power_switch | 2 | power box |
| battery_tap, battery_contacts | 2 | battery and its socket |

## 3 Motors

Read [assembly_cautions.md](assembly_cautions.md) first. The magnets can crush fingers. People with a pacemaker stay out of the room.

Numbers for the whole robot: F 3, M 11, S 7, XS 3, L 2, W 4. All of F, M, S and XS are built the same way.

### F, M, S, XS

1. **Stator.** Stack and bond the laminations (`stator`). Insulate the slots, wind the coils as written in the line `coils` of the parts list, put three switches (PTC 130 degrees) and one PT1000 into the winding heads, bind and impregnate. **EXPERT, motor winder.** Measure: the three phases equal within 2 %, insulation to the iron over 100 MOhm at 500 V.
2. Warm the rear housing `cup` to 100 degrees, let the stator slide in, set the snap ring `core_snap`.
3. **Rotor.** Press the iron ring `iron` onto the plate `bell`. Bond the magnets one by one, north and south in turn. Check with a pole finder. Bond the magnet ring `motor_scale`. Screw the plate to the shaft `rotor` with `bell_screws`.
4. **Gearbox.** Put the ring gear `ring` with its pins `ring_pins` into the front housing `front`, set `ring_snap`. Press the big crossed roller bearing `main_bearing` in and fix it with `trim` and `trim_screws`.
5. Put the needle bearings `needle2` into the planets `planet2`, the planets with their pins `pin2` into the output carrier `carrier2`. Grease. Put the carrier through the bearing and close it with `clamp` and `hold_screws`. The lugs of `clamp` are the end stops. Put the rubber pieces `bumpers` in their pockets.
6. First stage: planets `planet1` with bushes on `carrier1`, then into the ring gear.
7. **Board.** Heat sheet `heat_sheet` onto the housing, board on top, screws. Solder the three phase wires, plug the sensor film. Solder the power tabs. Measure again: no contact between 48 V and the housing.
8. **Rotor in.** Use a screw jig that holds the rotor in the middle. Lower it with the screw, never by hand. Turn it: no rubbing, gap even.
9. Close the housing with `case_screws`. Bond `out_scale` to the output, screw the output sensor board on, 0.6 to 1.0 mm away from it.
10. Turn the output by hand through the full travel. It must run smoothly and end softly at both stops.

### L (knees)

Same order, with these differences: the angle magnet sits in the shaft end (`motor_magnet` in its holder, glued and pressed). Ring gear 1 is held by the washer `retainer`. The power wires end in M4 lugs under `port_cap`. The output bearing is held by `trim`.

### W (wrist screws)

Screw rod, nut and rubber stop go in before the lid is closed, and the nut on the rod end is locked. Without the stop the rod can leave the nut under load.

### Every motor on the bench

Do chapter 12 step 1 with every motor before it goes into the robot: laboratory supply 48 V, current limit 1 A. Then let it run one hour at one third of its torque and look with the thermal camera. **EXPERT, electronics:** first motor of each size. A motor that is wrong is found in minutes here and in days when it is inside a leg.

## 4 Hands

Two hands, mirrored. Work on a white tray, the smallest screw is M2.

1. **Motors.** 11 finger motors and 5 palm motors per hand. Test each one alone as in chapter 12, step 4. Stick a label with its name on each (`index bend`, `thumb turn` and so on). The order on the board is the order of `FINGERS` in [computer/set_up.py](../computer/set_up.py).
2. **Palm frame.** `wrist_frame` onto `chassis`. Set the four palm motors of the fingers and the four finger motors that swing them into `chassis`. Fit `swing_crank`, `bend_crank_l`, `bend_crank_r` and the rods `rod`.
3. **Finger root, four times.** Drop the ring `root_index`, `root_middle`, `root_ring` or `root_little` from above over its stem on `chassis`. Push the pin `swing_dowel` (3 x 10) through ring and stem from the back.
4. **Finger, four times, on the tray.** Finger motor into `base_shell`. Hang the bone `mid_frame` on the motor. Put `end_hook`, `end_link1`, `end_rocker` (turn it in) and `end_link2` in place, then `tip_frame`. They bend the last joint together with the middle one. Move the finger by hand from straight to bent, 20 times. It must not stick.
5. Glue the two halves `mid_shell_..._front` and `mid_shell_..._back` round the bone. The back half of the little finger is two small pieces. Turn `tip_shell` over the tip, bond the pad `tip_pad`.
6. **Join.** Turn the finger over its root. Press the two pins `bend_dowel` (4 x 5) from the outside through the first part into the ring, with retaining compound on the ring side only. The finger must swing 10 degrees to each side and bend by 85.
7. **Thumb.** `thumb_post` from above into the bore of `wrist_frame`. From below the disc `thumb_post_head`, three M2 x 6 countersunk screws. Slide the fifth palm motor from the open side into the post. `thumb_gear`, `thumb_pinion` and the pin `thumb_pin`, then `thumb_base`, `thumb_mid_frame` and `thumb_tip_frame` with their motors as in a finger. `turn_crank` and its rod last.
8. Camera with its ring, then the two halves `palm_shell_front` and `palm_shell_back` round the wrist frame, glued along the edge. `palm_pad`, `web`, `thumb_muscle`.
9. **Board.** Solder the data wires and the 18 V wires to `hand_drive`, plug the 16 motor films, screw the board to the back of the frame, close `back_cover` with four M2 x 6.
10. `wrist_ball` goes on when the hand meets the arm, chapter 7.

The way of every part of index finger, thumb and palm into its place was calculated pair by pair. The other three fingers are built the same way. The order of the steps was not calculated for the hand, so build the first finger from plastic prints.

## 5 Lower body

Build each leg lying on the bench from the top down, first dry. Left and right are mirrored, except that the motors are the same on both sides: on the right side the screw circles are turned by 30 degrees.

### 5.1 Pelvis

1. Screw the turning motor S (`waist_yaw`, number 0) into `pelvis` **from below**, through the big side hole, output up. Six M3 x 8 from above (`set_s_fix`).
2. Tilt sensor `pelvis_sensor` on the front, two M2.5 screws, arrow forward. Plug its cable now, the place is hidden later.
3. Screw the ring `hip_ring_l` or `hip_ring_r` to each hip motor F (`hip_pitch`), six M5 x 10 (`set_f_fix`).
4. Push the motors in from the left and from the right. Eight M4 x 12 each into the pelvis (`set_ring_l`, `set_ring_r`). Lead the cables up through the slot in the middle.
5. Bond the rubber stops `stop_yaw`, `stop_hip`.

### 5.2 Hip

1. Screw `hip_link` to the output of the hip motor F: four pins 4 x 12 first, then six M5 x 14 at 9.5 Nm (`set_f_hip`).
2. Screw the motor M (`hip_roll`) into `hip_link`, six M4 x 10 (`set_m_fix`). It goes in with a turn of about 30 degrees.
3. Turn `hip_cup` over the motor. Pins 3 x 9 and six M4 x 16 into the output (`set_m_hip_l`, `set_m_hip_r`). On the far side push in the pin `hip_roll_pin` through the needle bearing and close the support ring `hip_band`, six M3 x 10 (`set_band`).
4. Hang `hip_yaw_tube` with the turning motor S (`hip_yaw`, six M3 x 8) from below on `hip_cup`, seven M4 x 12 (`set_tube`). Before that lay the crossed roller bearing `ring_70` around the tube.

### 5.3 Thigh

1. Press the needle bearings `needle_15` into the knee end of `thigh`. The inner one from the inside, the outer one from the outside through the wide hole. Bond the rubber stops `stop_knee` and `stop_knee_f`.
2. Push `thigh` over the turning motor from below. Two pins and eight M3 x 10 from below, through the motor opening of the thigh (`set_s_hip`). **This has to happen before the knee motor goes in.**
3. Slide the knee motor L in from the outside, with its six ears in the six slots. Six M5 x 16 (`set_l_fix`), long key from the outside.
4. From the inside, through the round window: `knee_crank` onto the output, four pins 5 x 10, two M6 x 14 (`set_kcrank`).
5. Hang the two rods `knee_rod` with their bushes `joint_t` on the crank pins, then the caps `rod_cap_16` with their countersunk screws.

### 5.4 Shin

1. Bench work first: press the bushes into the two bell cranks, the small links, the rods and the ears. Press the spherical balls `sph_` in through their loading slots. Every joint must swing freely.
2. Pitch motor M (`ankle_pitch`) from behind, six M4 x 10 from above (`set_m_fix`). It fits the wall with 0.05 mm of play, so clean the seat.
3. Roll motor S (`ankle_roll`) from behind, below the first one, six M3 x 8 from below (`set_s_fix`).
4. `ank_crank_p` on the pitch motor: lift it 8 mm and push it in from behind. Pins, screws (`set_ank_p` left, `set_ank_pr` right). `ank_link_p` the same way.
5. `ank_bell_p` from behind through the opening at the top, pin `pin_12` from the outside, screw M4 x 16.
6. `ank_bell_r` and `ank_link_r` through the window on the inner side. `ank_crank_r` with a turn of about 45 degrees. Pin `pin_8d`, plug `grub_10`.
7. Long rods: `ank_rod_p` from the front, `ank_rod_r` from below, turned.
8. Slide `knee_lever` into the slot from above. Six screws M5 from the inside, through the six holes.
9. Bring the knee together: the fork of the shin over the end of the thigh, `knee_axle` from the outside through shin, bearings and steel plate. Hang the knee rods on the pins of `knee_lever`, caps on.
10. Bend the knee by hand from 0 to 120 degrees. The rods must not touch the thigh or the lid.

### 5.5 Ankle and foot

1. Put one ear `ankle_ear` on each side pin of the cross `ankle_ball`. Hold the pair under the shin and screw the ears on from below, two M5 x 16 each (`set_ear`).
2. `foot_frame` onto `ankle_post`, six M5 x 14 from below (`set_foot`).
3. Bring the post to the cross from the back, so that the front pin goes into its bore. Put `ankle_post_ear` on the rear pin, two pins 3 x 12, three M4 x 10 (`set_post_ear`).
4. Hang the long rods on the post: front fork with `pin_8c`, side ball with `pin_10` and `ank_cap`.
5. Put the shoe `foot` over the post from above, then bond the sole `sole` under it.
6. Close the calf with `calf_cover`, sixteen M3 x 12 (`set_calf`, thread 6 to 7 mm deep in the shin) and one M3 x 8 at the bottom. **This lid carries load. The shin must not be loaded without it.** In the strength calculation the shin breaks if it is left out.

**EXPERT, mechanical:** pull the foot with a hand winch to 1.5 kN and look at every ankle screw afterwards.

## 6 Chest, waist and neck

Order matters here. The motor has to be in the waist before the cross, the cross before the chest.

1. Lay `ring_70` on the neck of the pelvis and put `abdomen` over it. Eight M3 x 10 and two pins into the output of the turning motor (`set_s_yaw`).
2. Motor M (`waist_roll`, number 1) into `abdomen` from behind, six M4 x 10 from the front (`set_m_fix`).
3. `ring_70` into its seat, then turn `waist_cross` in from the front, about 30 degrees. Four pins and four M4 x 16 into the output (`set_m_waist`).
4. Chest on the bench: motor F (`waist_pitch`, number 2) through the back, 48 mm to the right, then into its seat. Six M5 x 10 (`set_f_fix`). `waist_crank` with eight M5 x 16 (`set_f_waist`). It goes in turned by about 35 degrees.
5. Press the bushes `waist_bush_l` (10 mm long) and `waist_bush_r` (7.2 mm) into the lugs of the chest from outside.
6. **Three people or the hoist:** lower the chest over the cross until the holes are in line. Cool the pins `waist_pin` to minus 20 degrees and push them through the lugs into the cross from the outside. Set the snap rings `waist_snap`. To take a pin out, pull at its M4 thread.
7. `waist_rod` between crank and cross, bushes `joint_w`, caps.
8. Shoulder bearings: `ring_50` from the inside into the shoulder hole, then the ring `ring_50_spacer`, then the shoulder motor M (`shoulder_pitch`, numbers 4 and 9). The motor goes in turned by about 45 degrees and presses the bearing home through the spacer. Six M4 x 12 (`set_m_fix5`).
9. Neck: motor XS (`neck_yaw`, number 3) into `neck_can` from below, six M2.5 x 8 (`set_x_fix`). `neck_hub` onto its output, six M2.5 x 8 (`set_nout`). Then `neck_can` into the chest from above, eight M4 x 12 (`set_can`). `neck_post` onto the hub, two M4 x 25 across with lock nuts (`set_ncross`).
10. Brake resistors, eight M2.5 x 8 with lock nuts, thermal paste, on the side walls.
11. Power box without its boards, computer tray with the computer, fans with the duct, emergency stop button with its guard in the back door.

**EXPERT, mechanical:** the two waist pins carry up to 20 kN. Their fit in the cross (17 H7/p6) has to be measured and signed.

## 7 Arms

Build each arm on the bench and hang it on the robot at the end.

1. `shoulder_neck` with the spherical part `shoulder_ball`: four M5 x 16 (`set_neck5`). Motor M (`shoulder_roll`) into the ball, turned by about 30 degrees, six M4 x 10. Rear lid `shoulder_cap`, four M3 x 12 (`set_cap`), with its bearing `ball_30`.
2. `arm_plate` from the front onto the motor output, pins and eight M4 x 16 (`set_m_arm`). `arm_plate_back` from behind.
3. `arm_top` with its turning motor S (`shoulder_yaw`) from below between the two plates, seven M4 x 20 (`set_yoke`).
4. `ring_70` into `arm_top`, then `upper_arm` from below. Two pins, eight M3 x 10 from below through the opening for the elbow motor. **Before the elbow motor goes in.**
5. Needle bearings `needle_10` into the elbow end, one from each side. Elbow motor M from the inner side, M4 x 10 (`set_eb_l`, `set_eb_r`). `elbow_crank` with three pins and two M4 x 14. Rods, bushes, caps. Lid `elbow_motor_cover`.
6. Forearm: press `ball_35` and the ring `wr_ring`. Motor XS (`wrist_yaw`) onto the turning frame `wr_carrier`. The two motors W go into the frame, turned. `wr_guide` with the two pistons `wr_piston`, keys `wr_key`, rods `wr_rod`. Slide the whole unit into the forearm from above. Screws from the outside, six M3 x 10 (`set_wr_wall`).
7. `elbow_lever` onto the forearm from above, six screws M4. Bring the fork over the elbow, `elbow_axle` from the inner side. Rods on.
8. `wrist_sleeve` from below onto the turning frame, three M3 x 55 (`set_wr_long`). Wrist cross `wrist_ball` with its two front pins: push each pin from the inside of the sleeve wall outwards and put the clip on. Then the hand with `wr_axle_y`. **Do chapter 12 step 3 before the wrist rods are pinned to the hand.**
9. Hang the arm on the chest: `shoulder_neck` through the bearing from outside, pins and eight M4 x 16 into the shoulder motor (`set_m_neck`).

## 8 Wiring

Every wire with both ends is in [harness.csv](../hardware/electronics/wiring/harness.csv) (thick) and [signals.csv](../hardware/electronics/wiring/signals.csv) (thin). Work through both lists line by line and tick them off. **The battery stays out of the building until this chapter is finished.**

1. Make each branch on the table: cut, strip, crimp, label both ends with the names in the list. Red is plus.
2. The fuse of a branch sits at the power box. Where the wire gets thinner, the 20 A fuse sits in the cable at that place, in a holder that is taped to a bone of the robot.
3. Lead the wires through the slots next to the motors. Leave a loop at each joint. Move the joint through its full travel by hand and look: nothing pulls, nothing is pinched. Tie the wire on both sides of the joint, never at the joint.
4. The thin line carries data and both stop wires: `CANH`, `CANL`, `STO_A`, `STO_B`, shield. It goes from motor to motor. The last motor of each line gets the 120 ohm resistor.
5. Lines: 1 waist and left leg, 2 neck and right leg, 3 left arm and hand, 4 right arm and hand.
6. Emergency stop: two separate contacts, one for each stop line.
7. Ribbon between the two boards of the power box: 20 wires, straight. Conductor 4 stays cut.
8. Measure before you go on. Write the numbers down.

| Between | Must be |
|---|---|
| 48 V and minus, at the battery socket, no battery | over 1 kOhm, rising |
| 48 V and the metal of the robot | over 1 MOhm |
| minus and the metal of the robot | joined at one place only, at the power box |
| every fuse | under 5 mOhm |
| CANH and CANL of each line | 60 ohm |
| STO_A and STO_B, button pressed | no contact to 24 V |

**EXPERT, electronics:** looks at the whole harness and at the measurements.

## 9 Battery

**EXPERT, battery specialist, from here to the end of the chapter.** 26 cells hold 468 Wh. A short circuit melts tools and can set the pack on fire. Outside or under an extractor, sand and a metal box ready, goggles, no rings or watches, one pole always covered.

1. Measure every cell: voltage within 10 mV, resistance within 5 % of each other. Reject the rest.
2. Put the cells into `battery_holder`, 13 groups of 2. Check the direction of every cell twice.
3. Spot weld the strips `battery_strips`. Try the setting on two empty cells first: the strip must tear before the weld lets go.
4. Solder the 14 measuring wires of `battery_tap` from minus upwards. Measure 3.6 V steps before you plug them in. Two temperature sensors between the cells.
5. Insulators `battery_insulator`, the 100 A bolt fuse, then `battery_board`. Coat.
6. Slide all into `battery_case`, seal, gas membrane `battery_film` in front of the hole. Weld or bond the lid.
7. First charge with a laboratory supply at 1 A up to 50 V, then with the 54.6 V, 5 A charger. Never leave it alone. Look with the thermal camera.
8. The contacts at the bottom slide into `battery_contacts` in the chest. The door with its two M5 screws holds the pack.

The membrane has to be chosen and tested with a real pack. There is no safety test of this pack.

## 10 Covers

The robot can be tested without them, except `calf_cover`, which carries load. Leave them off until chapter 13 is done.

1. White plates (`chest_front`, `chest_back`, `chest_wing`, `thigh_plate`, `shin_plate`, `forearm_plate`, `elbow_plate`, `knee_cap`, `elbow_cap`): clean both sides with alcohol, eight dots of neutral-cure silicone, 6 mm wide and 1 mm high, along the edge. Hold with tape for 24 hours. To take one off, pull a nylon thread through the dots.
2. Thigh lids `thigh_lid_in` and `thigh_lid_out`: silicone all around. **They keep fingers out of the turning crank. Do not run the robot near people without them.**
3. Fabrics (`waist_knit`, `pelvis_knit`, `hip_knit`, `hip_seat`, `hip_fill`, `knee_knit`, `elbow_knit`, `wrist_knit`, `neck`, `ankle_cuff`): hook and loop tape along the edges. They are soft and are drawn up to 3 mm inside the hip motor and its yoke, so they stretch over them.
4. Head: cameras `head_b_camera` into the head, 42 degrees down, four dots of silicone each. Cables down through the neck with a loop for 70 degrees both ways. Head on `neck_post`, six M4 x 14 (`set_ntop`). Front glass and side strips with silicone.
5. Knitted suit: [hardware/suit](../hardware/suit/README.md).

The silicone joints were not calculated. A plate can come off in a fall.

## 11 First power

The robot hangs on the hoist by both eyes `lift_eyes`, soles 10 cm above the floor. Two people, one of them does nothing but hold the stop button.

1. **Without battery.** Laboratory supply, 48 V, limit 0.5 A, at the battery socket. Turn the key. The voltage behind the switch rises to 95 % in half a second. If the supply goes to its limit: key off, look for the short.
2. Measure 24 V, 18 V, 12 V and 5 V on the supply board.
3. Press the stop button. Both stop lines must go to zero. Release it, press start. The lamp turns green.
4. Pull the button cable off while the lamp is green. The robot must stop. Put it back.
5. Computer: `sudo computer/start.sh`. Then `python set_up.py list`. All 30 drives, both hands, the power box and the motion sensor have to answer. A drive that is missing has no power, a broken data wire or a wrong number.
6. Only now the battery. **EXPERT, electronics and battery.**

## 12 Teach every motor

Do step 1 on the bench for every motor (chapter 3) and again in the robot. The program is [computer/set_up.py](../computer/set_up.py). It asks two questions per motor, because it cannot see which way a part moved.

1. `python set_up.py drive 17` finds the order of the three phases, the angle of the magnets and the direction. When it asks for the positive direction, use this table. Directions are the robot's own left and right.

| Number | Joint | Motor | Positive direction | Travel |
|---|---|---|---|---|
| 0 | `waist_yaw` | S | chest turns to its own left | -75 to 75 degrees |
| 1 | `waist_roll` | M | chest leans to its own right | -20 to 20 degrees |
| 2 | `waist_pitch` | F | chest bends forward | -20 to 60 degrees |
| 3 | `neck_yaw` | XS | head turns to its own left | -70 to 70 degrees |
| 4 | `left_shoulder_pitch` | M | arm swings backward | -180 to 60 degrees |
| 5 | `left_shoulder_roll` | M | arm goes up sideways, away from the body | 3 to 110 degrees |
| 6 | `left_shoulder_yaw` | S | upper arm turns outward | -90 to 90 degrees |
| 7 | `left_elbow` | M | arm stretches (bending is negative) | -120 to 0 degrees |
| 8 | `left_wrist_yaw` | XS | forearm turns outward | -90 to 90 degrees |
| 9 | `right_shoulder_pitch` | M | arm swings backward | -180 to 60 degrees |
| 10 | `right_shoulder_roll` | M | arm goes in, towards the body | -110 to -3 degrees |
| 11 | `right_shoulder_yaw` | S | upper arm turns inward | -90 to 90 degrees |
| 12 | `right_elbow` | M | arm stretches (bending is negative) | -120 to 0 degrees |
| 13 | `right_wrist_yaw` | XS | forearm turns inward | -90 to 90 degrees |
| 14 | `left_hip_pitch` | F | leg swings backward (lifting the knee is negative) | -115 to 25 degrees |
| 15 | `left_hip_roll` | M | leg goes out sideways | -8 to 30 degrees |
| 16 | `left_hip_yaw` | S | toes turn outward | -30 to 25 degrees |
| 17 | `left_knee` | L | knee bends | 0 to 120 degrees |
| 18 | `left_ankle_pitch` | M | toes go down | -40 to 35 degrees |
| 19 | `left_ankle_roll` | S | inner edge of the foot goes down | -20 to 20 degrees |
| 20 | `right_hip_pitch` | F | leg swings backward (lifting the knee is negative) | -115 to 25 degrees |
| 21 | `right_hip_roll` | M | leg goes in, towards the other leg | -30 to 8 degrees |
| 22 | `right_hip_yaw` | S | toes turn inward | -25 to 30 degrees |
| 23 | `right_knee` | L | knee bends | 0 to 120 degrees |
| 24 | `right_ankle_pitch` | M | toes go down | -40 to 35 degrees |
| 25 | `right_ankle_roll` | S | outer edge of the foot goes down | -20 to 20 degrees |
| 26 | `left_wrist_rod_a` | W | rod goes out of the forearm | 20 mm, finds its own zero |
| 27 | `left_wrist_rod_b` | W | rod goes out of the forearm | 20 mm, finds its own zero |
| 28 | `right_wrist_rod_a` | W | rod goes out of the forearm | 20 mm, finds its own zero |
| 29 | `right_wrist_rod_b` | W | rod goes out of the forearm | 20 mm, finds its own zero |

2. Zero: put the joint at a known angle with the angle gauge, then `python set_up.py zero left_knee 5`. At zero the robot stands upright with straight legs and hanging arms, palms facing back, elbows and knees straight. Waist and ankles have rods, so they need both angles at once, forward first: `python set_up.py zero left_ankle_pitch 3 0`.
3. Wrist rods, not yet pinned to the hand: `python set_up.py rod 26`. The rod runs to its lower stop and fills its position table. Then pin it.
4. Hands: `python set_up.py finger left 5`, 16 times per hand.
5. Cameras: glue a chess board of 9 x 6 inner corners, 25 mm squares, on a flat plate. `python tools/lens.py 0 0`, then `python tools/lens.py 1 2`.
6. `python set_up.py list` shows what is still missing. In the simulation all 30 joints, 26 zeros and 32 hand motors passed this in one go.

## 13 First steps

Ground rules: the robot hangs on the hoist in every test. The rope is slack while it stands, and short enough that the knees cannot touch the floor. Nobody within 3 m. One person on the stop button, one on the hoist. When it falls, let it fall into the rope.

| Step | What | Go on if |
|---|---|---|
| 1 | Hanging: move every joint slowly by 10 degrees, one after the other | right joint, right way, no noise, no heat |
| 2 | Hanging: `python run.py stand`, stop button pressed while it holds its pose | the motors switch off after about 3 s |
| 3 | Weigh the robot. Calculated: about 79 kg | within 2 kg. If not, put the measured weight into the model and repeat the simulation first |
| 4 | Lower it until the soles carry half of the weight, then all of it | stands still for one minute |
| 5 | Stop button while standing | sits down into the rope |
| 6 | Pull the plug of the computer, then one data cable | sits down each time |
| 7 | `python run.py walk 1`, with slack rope moving along | five times without a fall |

**EXPERT, mechanical and safety:** be there for steps 4 to 7. After each day: every painted screw line still in one piece, no crack at shin, thigh and waist cross, temperature of the motors written down.

The control programs learned everything in simulation. A real robot has play, friction and delay that nobody measured yet. Expect that step 4 or 7 fails at first. Then measure (step response of each joint, weight, friction), put the numbers into the model and train again.

A fall without power was simulated: the chest hits with 2.6 to 3.1 m/s. The rope is there for this.

## 14 Dishes

1. `python tools/print_markers.py`, print at 100 % on matt paper. A black square on the bench sheet must measure 60.0 mm.
2. Glue the markers on bench, cup, plate and draining stand as written on the sheets. Bench height 0.90 m, clear depth 0.66 m. The arrow points away from the robot.
3. `python run.py cup`, then `python run.py plate`, first with a plastic cup and a plastic plate.
4. The program stops if it cannot see enough markers. It does not guess.

## What this manual cannot tell you

| Open | Who can close it |
|---|---|
| Tolerances and fits of every machined face | mechanical engineer, before the order |
| Order of the steps and access inside the hands | first printed hand |
| Whether a hand with a key reaches every screw | first leg made of plastic prints |
| Torque of screws in printed metal | pull-out tests |
| Heat of motors and boards at full load | bench |
| Whether the emergency stop is good enough | safety engineer. A stop button without a cable is not in the design |
| Burst membrane of the battery | battery specialist |
| How the real joints differ from the simulation | measurements in chapter 13 |
