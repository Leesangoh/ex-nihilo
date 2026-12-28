# Training

The robot, two kitchen jobs and the learning code. Physics: MuJoCo on the CPU for scoring, mujoco-warp on one NVIDIA GPU for learning.

```bash
bash setup.sh                 # once: Python, packages and caches all land in this folder
. ./env.sh
python whole_cup.py --body ../policies/balance.pt --cup ../policies/plate.pt --job plate --trials 64 --jobs 8      # score, no GPU
```

## Train it yourself

| Step | Command | Time on one L40S |
|---|---|---|
| Balance: walk, squat, lean while the arms move | `bash start.sh body1 --set task=body` | roughly 1 hour |
| Cup, arm and hand alone on a moving torso | `bash start.sh cup1 --set task=cup envs=4096 iters=6500 cmd_start=.4 std0=.25 entropy=.001` | roughly 1 hour |
| Cup, whole robot | `bash start.sh cup2 --init runs/cup1/latest.pt --set task=whole job=cup envs=2048 iters=1500 cmd_start=1.` | 32 minutes |
| Plate, whole robot | `bash start.sh plate1 --set task=whole job=plate envs=4096 iters=6000 cmd_start=.5 std0=.13 entropy=0 done_w=.3` | about 2 hours |

`bash status.sh` shows how it goes, `bash stop.sh` saves and stops. The same start line again goes on from the last checkpoint.
The whole-robot tasks read the balance network from `runs/body1/latest.pt`; to use ours: `mkdir -p runs/body1 && cp ../policies/balance.pt runs/body1/latest.pt`.

The plate network in `policies/` came from several shorter runs while we were still changing the rewards and the speed of the motion. The single line above has the final settings, but we have not run it from start to finish.

## Reference motions

`robot/cup_plans.npz` (760) and `robot/plate_plans.npz` (524) are ready to use. To make new ones:

```bash
python -m walk.cup_plan --tries 1200 --jobs 48
python -m walk.plate_plan --tries 1500 --jobs 48        # about 20 minutes on 48 cores
```

## Files

| File | What it does |
|---|---|
| `walk/body.py` | balance task |
| `walk/cup.py`, `walk/whole.py` | dish jobs, arm alone and whole robot |
| `walk/jobs.py` | what differs between cup and plate, and when a dish counts as put away |
| `walk/cup_plan.py`, `walk/plate_plan.py` | planners |
| `walk/ppo.py`, `train.py` | learning |
| `whole_cup.py` | scoring on ordinary MuJoCo |
| `film_cup.py` | records robots for the film |
| `robot/build_model.py` | physics model from the CAD numbers |

## When a dish counts

- **Cup**: upside down, within 4 cm of its place, standing on the rack, at rest.
- **Plate**: upright in the slot it was meant for, not turned by more than about 9 degrees, at rest.

## Random in every trial

Place of the dish (1.5 cm each way), place of the robot (1.5 cm), weight (cup 0.12 to 0.45 kg, plate 0.30 to 0.60 kg), friction of the hand (0.3 to 0.9), joint sensor offsets, noise on every sensor value.
