"""All settings in one place. Any of them can be changed from the command line: --set push=0.8 envs=8192"""
from dataclasses import dataclass, asdict, fields


@dataclass
class Cfg:
    task: str = "walk"               # walk; body: walking, squatting, leaning and moving arms in one controller (walk/body.py); cup: cup into the dishwasher (walk/cup.py)
    # scale of the run (per GPU)
    envs: int = 4096
    horizon: int = 24
    iters: int = 3000
    seed: int = 1
    # task
    episode_s: float = 20.0
    vx: tuple = (-0.5, 1.0)          # m/s, full range of the forward command
    vy: float = 0.3                  # m/s, either side
    wz: float = 0.8                  # rad/s, either way
    p_stand: float = 0.12            # share of commands that say "stand still"
    cmd_start: float = 0.4           # command range starts at this share and grows with skill (1 = full from the start)
    period: float = 0.8              # s for a left and a right step
    swing: float = 0.38              # share of the period that one foot is in the air
    lift: float = 0.07               # m, sole height asked for in mid swing
    gait_ff: float = 0.22            # rad, our own leg-lift pattern added to the joint targets (0 turns it off)
    # reality gap (1 = full strength, 0 = none)
    dr: float = 1.0                  # masses, centre of mass, friction, inertia, gains, strength, zero offsets
    noise: float = 1.0
    max_act_delay: int = 4           # in 5 ms steps, drawn per episode
    max_obs_delay: int = 1           # in 20 ms steps, drawn per episode
    push: float = 0.6                # m/s sideways or forward kick
    push_every: tuple = (3.0, 7.0)   # s
    heat_tau: float = 5.0            # s, averaging time of the motor heating estimate
    # reward weights
    w_lin: float = 2.0
    w_yaw: float = 1.0
    w_alive: float = 0.5
    w_contact: float = 1.0
    w_swing: float = 0.6
    w_slip: float = 0.3
    w_flat: float = 2.0
    w_up: float = 4.0
    w_height: float = 20.0
    w_vz: float = 1.0
    w_wxy: float = 0.05
    w_torque: float = 0.3
    w_heat: float = 0.5
    w_rate: float = 0.03
    w_limit: float = 4.0
    w_pose: float = 1.0
    w_arm: float = 0.3
    w_feet: float = 8.0
    w_impact: float = 0.3
    fall: float = 1.0
    # task body only
    h_low: float = 0.55              # m, lowest pelvis height asked for (0.775 = upright)
    lean: float = 0.9                # rad, furthest forward lean of the upper body asked for
    p_still: float = 0.45            # share of commands that say "stay on the spot" (with squats, leaning and arm work)
    p_arms: float = 0.75             # share of arm goals that move the arms, the rest lets them hang and swing
    payload: float = 1.5             # kg, up to this much in each hand
    p_bar: float = 0.25              # chance per command that a low bar is put in the way
    p_plate: float = 0.35            # chance per command that a plate of up to 3 cm lies in the way
    w_h: float = 1.0
    w_lean: float = 1.0
    w_still: float = 0.6
    # task cup only
    cup_arm: float = 0.12            # rad, what one unit of the network's output adds to an arm joint
    cup_hand: float = 0.25           # rad, same for a hand joint
    cup_off: float = 0.025           # m, how far the cup may stand from where the plan expects it
    cup_tol: float = 0.03            # m, how close to its place it must end
    cup_rate: float = 0.02
    # task whole only (a kitchen job on the standing robot)
    done_w: float = 3.               # weight of having put the thing away (it is paid at the last step and counts on into the value estimate)
    job: str = "cup"                 # cup: counter to upper rack, plate: draining stand to lower rack
    body_policy: str = "runs/body1/latest.pt"   # the trained balance, kept as it is
    bank: int = 6                    # how many ready-to-reach starts each world prepares
    # learning
    hidden: tuple = (512, 256, 128)
    std0: float = 0.4
    lr: float = 5e-4
    lr_max: float = 2e-3
    kl: float = 0.02
    clip: float = 0.2
    gamma: float = 0.99
    lam: float = 0.95
    epochs: int = 5
    minibatches: int = 4
    entropy: float = 0.003
    grad_clip: float = 1.0
    mirror: bool = True              # also learn from the left-right mirror image of every sample

    def update(self, items):
        types = {f.name: type(getattr(self, f.name)) for f in fields(self)}
        for k, v in (items.items() if isinstance(items, dict) else (s.split("=", 1) for s in items)):
            if k not in types: raise SystemExit(f"unknown setting: {k}")
            if isinstance(v, str):
                t = types[k]
                v = v.lower() in ("1", "true", "yes") if t is bool else tuple(type(getattr(self, k)[0])(x) for x in v.strip("()").split(",") if x) if t is tuple else t(v)
            setattr(self, k, tuple(v) if types[k] is tuple else v)
        return self

    def dict(self):
        return asdict(self)
