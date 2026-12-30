"""Every thin cable of the robot: from which plug to which, which wire on which pin, length, kind of wire. Lengths come from the joint positions of the physics model, plus 15 %, plus 6 cm of slack at every joint."""
import csv, os
import mujoco, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); m = mujoco.MjModel.from_xml_path(os.path.join(R, 'training/robot/whole.xml')); d = mujoco.MjData(m); mujoco.mj_forward(m, d)
P = {m.joint(i).name: d.xanchor[i].copy() for i in range(m.njnt) if m.jnt_type[i] == 3}; P['box'] = P['waist_pitch'] + [0, 0, .22]; P['panel'] = P['box'] + [-.08, .03, -.20]; P['pelvis'] = P['waist_yaw'] + [.045, 0, -.03]; P['head'] = P['neck_yaw'] + [.05, 0, .13]
for s in ('left', 'right'): P[s + '_hand'] = P[s + '_wrist_side'] + [0, 0, -.06]
A = '4 x 0.14 mm2, two twisted pairs, shield, for moving cables (over 5 million bends)'; T = 'AWG 26 thin wall'; rows = []


def L(*p): return round(1000 * (sum(np.linalg.norm(P[a] - P[b]) for a, b in zip(p, p[1:])) * 1.15 + .06 * (len(p) - 1) + .05))
def add(cable, a, b, pins, length, kind, note=''): rows.append([cable, a, b, pins, length, kind, note])
BUS = 'pin 1 CANH, 2 CANL (pair 1), 3 STO_A, 4 STO_B (pair 2), shield on 5'; ON = 'J5: 1 CANH, 2 CANL, 3 STO_A, 4 STO_B, soldered to a tail of four AWG 30 wires, 80 mm. The tail joins this cable outside the motor, see tails.csv. Shield joined and insulated there'; END = 'last board: solder the 120 ohm resistor that is marked not fitted'
def chain(name, plug, nodes, end=END):
    prev = 'box'; before = f'power_supply {plug}'
    for i, (j, n, via) in enumerate(nodes): add(name, before, f'drive {n}, {j}', BUS if i == 0 else ON.replace('J5: ', 'four pin GH plug of the knee motor: ').replace('soldered to a tail of four AWG 30 wires, 80 mm', 'on a tail of four AWG 26 wires, 80 mm') if 'knee' in j else ON, L(prev, *via, j), A, end if i == len(nodes) - 1 else ''); prev, before = j, f'drive {n}, {j}'


leg = lambda s, k: [(f'{s}_{j}', k + i, ()) for i, j in enumerate(('hip_pitch', 'hip_roll', 'hip_yaw', 'knee', 'ankle_pitch', 'ankle_roll'))]
chain('CAN 1', 'J16', [('waist_pitch', 2, ()), ('waist_roll', 1, ()), ('waist_yaw', 0, ())] + leg('left', 14))
chain('CAN 2', 'J17', [('neck_yaw', 3, ())] + [(j, n, ('box', 'waist_pitch', 'waist_yaw') if i == 0 else v) for i, (j, n, v) in enumerate(leg('right', 20))])          # up to the neck and back down: one line without a branch
for s, c, k, w, plug, b in (('left', 'CAN 3', 4, 26, 'J18', 0), ('right', 'CAN 4', 9, 28, 'J19', 4)):
    chain(c, plug, [(f'{s}_{j}', k + i, ()) for i, j in enumerate(('shoulder_pitch', 'shoulder_roll', 'shoulder_yaw', 'elbow', 'wrist_yaw'))] + [(f'{s}_wrist_pitch', w, ()), (f'{s}_wrist_side', w + 1, ())], '')
    add(c, f'drive {w + 1}, {s} wrist rod b', f'{s} hand_drive J2', 'to pin 1 CANH, 2 CANL, 3 STO_A, 4 STO_B, shield on 5', L(f'{s}_wrist_side', f'{s}_hand'), A, 'end of the line: 120 ohm across pins 1 and 2 in the plug')
    add('HAND 18 V', 'power_supply J6, through a Y', f'{s} hand_drive J1', '1 +18 V red, 2 GND black', L('box', f'{s}_shoulder_pitch', f'{s}_elbow', f'{s}_wrist_side', f'{s}_hand'), 'AWG 16 silicone', '10 A fuse in each branch of the Y')
add('COMPUTER CAN', 'power_supply J20', 'computer, four CAN-FD plugs', '1-2 CAN 1, 3-4 CAN 2, 5-6 CAN 3, 7-8 CAN 4, each pair twisted, H first', 250, 'four twisted pairs AWG 26', '120 ohm at the computer end of each pair. The boards of the power box have the other one')
add('COMPUTER 24 V', 'power_supply J7', 'computer power input', '1 +24 V, 2 GND', 250, 'AWG 18 thin wall')
add('RIBBON', 'power_switch J90', 'power_supply J90', 'straight, conductor 4 cut out', 60, '20 wire ribbon, 1 mm pitch, 2 mm plugs', 'the two plugs mirror each other: board pin 1 meets pin 2')
add('VBUS LINK', 'power_switch J91, J92', 'power_supply J91, J92', 'VBUS to VBUS through a 20 A 58 V fuse, GND to GND, M3 ring lugs', 160, 'AWG 14 silicone', 'the fuse holder lies under the lid of the power box. It backs up F18 and F24, which break only 200 A')
add('PACK', 'socket of the power box, 6 mm pins', 'power_switch J20 (+), J21 (-)', '+ red, - black, M5 ring lugs', 90, 'AWG 8 silicone', 'crimped lugs, no solder')
add('CELL TAPS', 'socket of the power box, two battery_contacts boards with spring pins', 'power_switch J1', 'left board W1 to W8: B0 to B7. Right board W1 to W8: B8 to B13, NTC1, NTC2. J1 pin 1 to 16 in the same order', 120, 'AWG 28, 100 V', 'measure every pin with the battery in and this plug out: each step one cell higher')
add('KEY', 'power_switch J20 through its own 2 A fuse', 'key switch (panel at the back)', 'one wire', L('box', 'panel') + 150, 'AWG 22 thin wall', 'live whenever the battery is in: fuse within 5 cm of the lug')
add('KEY', 'key switch', 'power_supply J4 pin 2', 'KEYED. J4 pin 1 stays empty', L('box', 'panel') + 150, 'AWG 22 thin wall')
add('STOP BUTTON', 'power_supply J3', 'stop button, two contacts that open', 'pin 1 to contact A, pin 3 to contact B. The other sides go on to the socket of the remote stop', 220, 'four wires ' + T, 'A and B must never share a wire')
add('REMOTE STOP', 'stop button (second side of A and B) and power_supply J3 pins 2 and 4', 'socket with 6 pins, female contacts (panel at the back)', 'pin 1 from contact A, pin 2 to J3 pin 2, pin 3 from contact B, pin 4 to J3 pin 4', L('box', 'panel') + 260, 'four wires ' + T, 'in series with the button. The bridge plug joins 1 with 2 and 3 with 4. Without any plug the robot cannot start')
add('REMOTE STOP SUPPLY', 'the 24 V plug of the computer, through its own 2 A fuse', 'socket with 6 pins', 'pin 5 +24 V, pin 6 GND', L('box', 'panel') + 150, 'AWG 22 thin wall', 'for a receiver: 9 to 36 V, at most 8 W')
add('START AND LAMP', 'power_supply J23 pins 1 to 4', 'start button, lamp (panel at the back)', '1 START and 2 GND to the button. 3 red +, 4 green +, their common - to 2', L('box', 'panel') + 150, 'four wires ' + T)
add('TEMPERATURES', 'power_supply J23 pins 5 to 8', 'NTC on a brake resistor (5, 6), NTC in the outgoing air (7, 8)', '10 kOhm NTC 103AT-2', 300, 'four wires ' + T)
add('FAN 1, FAN 2', 'power_supply J21, J22', 'fans', '1 GND black, 2 +12 V red, 3 tacho blue, 4 empty', 200, 'wires of the fan')
add('BRAKE', 'power_switch J2', 'two resistors 1.5 ohm 50 W in series', '1 VBUS through a 10 A fuse, 2 switch', 300, 'AWG 16 silicone')
add('CHARGE', 'power_supply J91 (VBUS stud) and J92', 'round socket at the back, female contacts', 'pin 1 + through a 10 A 58 V fuse at the stud, pin 2 -', L('box', 'panel') + 150, 'AWG 18 thin wall', 'only charge with the key on, the start button not pressed, a person in the room')
add('MOTION SENSOR', 'Xsens MTi-630 (pelvis), RS232', 'computer USB, through the RS232 to USB cable of the maker', 'as in the hardware manual of the maker', L('pelvis', 'waist_yaw', 'waist_pitch', 'box'), 'five wires AWG 28, shield', 'supply 5 V from the USB side')
add('HEAD CAMERAS', 'two cameras in the head', 'computer USB 3', 'USB-C plugs with screws', L('head', 'neck_yaw', 'box'), 'USB 3 cable, thin and flexible, at most 1 m', 'two cables, on two different USB controllers')
for x, w in (('F', 3), ('M', 11), ('S', 7), ('XS', 3), ('L', 2)): add('INSIDE A MOTOR', f'drive_{x} J3', f'sense_out_{"S" if x in ("S", "XS", "L") else x}', '1 +3V3, 2 GND, 3 SCK, 4 MISO, 5 MOSI, 6 CS, soldered film', 0, 'part of the film', f'{w} pieces'); add('INSIDE A MOTOR', f'drive_{x} J4', 'winding', '1-2 three PTC 130 C in series, 3-4 PT1000', 60, 'AWG 30 PTFE', f'{w} pieces')
add('INSIDE A WRIST', 'drive_W J6', 'sense_wrist_motor', '1 +3V3, 2 GND, 3 SCK, 4 MISO, 5 MOSI, 6 CS_MOTOR', 40, 'AWG 30', '4 pieces'); add('INSIDE A WRIST', 'drive_W J3', 'sense_wrist_rods, pads of rod a or b', '1 +3V3, 2 GND, 3 SCK, 4 MISO, 5 MOSI, 6 CS_OUT', 60, 'AWG 30', '4 pieces')
add('INSIDE A WRIST', 'drive_W JA JB JC', 'three joints on sense_wrist_motor', 'U V W', 30, 'AWG 24', '4 pieces'); add('INSIDE A HAND', 'hand_drive J3xy', 'motor xy', 'U V W, any order: the set-up finds it', 90, 'wires of the winding', '16 for each hand'); add('INSIDE A HAND', 'hand_drive J4xy', 'sense_finger or sense_palm of motor xy', '10 pin film plug, contacts down', 0, 'part of the film', '16 for each hand')
if __name__ == '__main__':
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'signals.csv'), 'w', newline='') as f: w = csv.writer(f); w.writerow(['cable', 'from', 'to', 'wires', 'length mm', 'kind of wire', 'note']); w.writerows(rows)
    for r in rows: print(r[0], '|', r[1], '->', r[2], '|', r[4])
    c = [r for r in rows if r[0][:3] == 'CAN']; print({k: sum(r[4] for r in c if r[0] == k) for k in sorted({r[0] for r in c})}, 'mm per line')
