# Hardware

Designed from the motor windings up. Nothing here has been built or measured. Read [../docs/safety_review.md](../docs/safety_review.md) before you use any of it.

| Folder | What | Peak |
|---|---|---|
| `motor_L` | knee motor, two-stage planetary gear | 300 Nm |
| `joint_motors` | four sizes for the other joints: F, M, S, XS | see `joint_motors.json` |
| `wrist_motor_W` | hollow linear motor of the wrist, pushes a rod | 870 N |
| `hand_motors` | palm motor and finger motor of the hand | see `motors.json` |
| `hand` | the hand with its 16 motors | |
| `robot` | the whole robot, 1.60 m, with all of the above in place | |
| `parts` | **3D file and drawing of every part that has to be made**, with fits, threads and a list | |
| `gears` | order data for all gears | |
| `jigs` | tools for putting the motors together | |
| `suit` | the knitted suit and its mark, STL and the scripts that make it | |
| `electronics` | 19 circuit boards, order files, simulations, wiring list. See [../docs/electronics.md](../docs/electronics.md) | |
| `generator` | the scripts that sized the motors and wrote most of the parts | |

`robot/tools/linkage_poses.py` calculates where every rod, crank and link of ankle and waist really is for a given pose, and writes an assembly with 21 poses side by side to look for collisions. The 3D page moves them with fixed ratios, which is only right near the middle of the travel.

## File types

- `*.step`: opens in any CAD program.
- `source/*.part.txt`, `source/main.asm.txt`: the editable originals in Partdown, the text CAD language of Claude's 3D Builds. Every size is a named parameter. The STEP files were made from these.
- `source/*.test.txt`: load cases of the strength checks, with what counts as a pass. The stress pictures are left out because they can be calculated again.
- `parts_list*.csv`: what to buy and what to make.

## About `generator`

These are the working scripts, kept so that every number can be traced. They were run step by step while the design grew and are not a one-click build. Files called `fixNN.py` are single changes in the order they were made. Paths start with `WORK/`, which stands for the folder they were run in. The files in `source` are the reference. The labels inside `generator/robot` are Korean, because these scripts search for the Korean names that the drawings had at the time. The drawings in `source` are in English now and have been changed by hand since, so the scripts do not reproduce them any more.
