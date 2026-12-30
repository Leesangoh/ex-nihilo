# Actuator size for each joint

Early sizing study. All values are calculated estimates, nothing was measured. At that time only the knee unit L was drawn. The present motors: `hardware/robot/cad_links.json`.

| Joint | Static peak Nm | Needed peak Nm | Space then, mm | Possible 3 s / 10 s Nm | Verdict | Choice |
|---|---|---|---|---|---|---|
| hip_pitch | 93.7 | 141 | 124x45 | 101 / 81 | too weak | F |
| hip_roll | 65.2 | 98 | 80x52 | 68 / 41 | too weak | M |
| hip_yaw | 26.3 | 39 | 80x52 | 68 / 41 | fits | S |
| knee | 79.2 | 158 | 122x92 | 300 / 236 | fits | L |
| ankle_pitch | 83.1 | 125 | 80x52 | 68 / 41 | too weak | M |
| ankle_roll | 25.9 | 39 | 80x52 | 68 / 41 | fits | S |
| waist_yaw | 33.0 | 50 | 94x32 | none | too weak | yaw_flat |
| waist_roll | 53.2 | 80 | 80x52 | 68 / 41 | too weak | M |
| waist_pitch | 115.5 | 173 | 80x52 | 68 / 41 | too weak | F |
| neck_yaw | 2.0 | 3 | 58x50 | 19 / 11 | fits | XS |
| shoulder_pitch | 43.4 | 65 | 80x52 | 68 / 41 | too weak | M |
| shoulder_roll | 43.4 | 65 | 80x52 | 68 / 41 | too weak | M |
| shoulder_yaw | 20.6 | 31 | 58x50 | 19 / 11 | too weak | S |
| elbow | 21.0 | 31 | 58x50 | 19 / 11 | too weak | S |
| wrist_yaw | 4.2 | 6 | 58x50 | 19 / 11 | fits | XS |
| wrist_pitch | 4.9 | 7 | 58x50 | 19 / 11 | fits | XS |

## Chosen units

| Unit | Size mm | 3 s Nm | 10 s Nm | Continuous Nm | Mass kg |
|---|---|---|---|---|---|
| L | 122x92 | 300 | 236 | 90 | 2.69 |
| F | 124x50 | 175 | 122 | 75 | 1.62 |
| M | 84x64 | 126 | 88 | 52 | 0.95 |
| S | 66x56 | 44 | 28 | 22 | 0.52 |
| XS | 54x46 | 10 | 6 | 4 | 0.28 |
| yaw_flat | 100x42 | 54 | 33 | 23 | 0.89 |

Assumptions and limits are under `assumptions` in actuators_needed.json. Formulas: actuator_size_model.py. Torque by pose: required_static.json.
