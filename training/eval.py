#!/usr/bin/env python3
"""Play and score a trained controller, without exploration noise and without resets.

    python eval.py --ckpt runs/walk1/latest.pt --video walk.mp4            # GPU
    python eval.py --ckpt runs/walk1/latest.pt --engine cpu --trials 32     # no GPU

A trial counts as WALKED only if the robot stays up for the whole time, moves at half the asked speed or more
(for a turn: half the asked turn rate) and sets its feet down in turn at least once a second.
--test mild: small randomisation, no pushes.  --test hard: full randomisation, late sensors and motors, kicks up to 0.6 m/s.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch
from walk.cfg import Cfg
from walk.env import Env, PDT
from walk.ppo import Policy
from walk.robot import XML

CASES = [("stand", 0, 0, 0), ("forward 0.3", .3, 0, 0), ("forward 0.6", .6, 0, 0), ("forward 1.0", 1., 0, 0), ("back 0.3", -.3, 0, 0), ("sideways 0.2", 0, .2, 0), ("turn 0.5", 0, 0, .5)]
TEST = {"mild": dict(dr=.3, noise=.5, push=0., max_act_delay=1, max_obs_delay=0), "hard": dict(dr=1., noise=1., push=.6, max_act_delay=4, max_obs_delay=1)}


def load(path, dev, envs, test, seed, engine, threads):
    ck = torch.load(path, map_location=dev, weights_only=True); cfg = Cfg().update(ck["cfg"]); trained = Cfg().update(ck["cfg"])
    cfg.update(dict(TEST[test], envs=envs, seed=seed, episode_s=1e6)); env = Env(cfg, dev, engine, 0, threads); env.auto = False
    net = Policy(env.obs_dim, env.priv_dim, env.na, cfg.hidden, cfg.std0).to(dev); net.load_state_dict(ck["net"]); net.eval()
    if ck["robot_sha"] != env.R.info["source_sha256"]: print("NOTE: this controller was trained on another version of the robot file")
    return env, net, trained, ck


@torch.no_grad()
def play(env, act, cmds, seconds, keep=False):
    n, dev = env.n, env.dev; ids = torch.arange(n, device=dev); env.cmd[:] = cmds; env.reset(ids); T = int(seconds / PDT)
    alive = torch.ones(n, dtype=torch.bool, device=dev); life = torch.zeros(n, device=dev); v = torch.zeros(n, 3, device=dev); nv = torch.zeros(n, device=dev); steps = torch.zeros(n, device=dev)
    last = torch.full((n,), -1, device=dev); up = torch.ones(n, 2, dtype=torch.bool, device=dev) & False; tq2 = torch.zeros(n, env.R.n, device=dev); peak = torch.zeros(n, env.R.n, device=dev); path = []; err = torch.zeros(n, device=dev)
    for t in range(T):
        o, _ = env.observe(); _, fell, _ = env.step(act(o)); alive &= ~fell; life += alive * PDT; tq2 += env.tq * alive[:, None]; peak = torch.maximum(peak, env.tau.abs() * alive[:, None])
        if t * PDT >= 2:
            v += torch.cat([env.lin_v[:, :2], env.sim.qvel[:, 5:6]], 1) * alive[:, None]; nv += alive; err += env.lin_err * alive
        con = env.fz > 25.
        for f in (0, 1):
            down = con[:, f] & up[:, f] & (last != f) & alive; steps += down; last = torch.where(down, f, last)
        up = (up | (env.S("left_pos")[:, 2:] > .02) * torch.tensor([[True, False]], device=dev) | (env.S("right_pos")[:, 2:] > .02) * torch.tensor([[False, True]], device=dev)) & ~con
        if keep: path.append(env.sim.qpos.clone().cpu())
    k = (life / PDT).clamp(min=1)[:, None]
    return dict(alive=alive.cpu(), life=life.cpu(), vel=(v / nv.clamp(min=1)[:, None]).cpu(), steps=steps.cpu(), rms=(tq2 / k).sqrt().cpu(), peak=peak.cpu(), err=(err / nv.clamp(min=1)).cpu(), path=torch.stack(path).numpy() if keep else None)


def render(out, tracks):
    """tracks: list of (caption, qpos over time at 50 Hz)"""
    import imageio.v2 as iio, mujoco
    from PIL import Image, ImageDraw, ImageFont
    m = mujoco.MjModel.from_xml_path(XML); d = mujoco.MjData(m); r = mujoco.Renderer(m, 540, 720); w = iio.get_writer(out, fps=25, codec="libx264", quality=7, macro_block_size=4); font = ImageFont.load_default(20)
    for cap, q in tracks:
        for t in range(0, len(q), 2):
            d.qpos[:] = q[t]; mujoco.mj_forward(m, d); r.update_scene(d, "side"); im = Image.fromarray(r.render()); dr = ImageDraw.Draw(im)
            for i, line in enumerate((cap + f"   {t*PDT:4.1f} s").split("\n")): dr.text((14, 10 + 26 * i), line, fill=(20, 20, 25), font=font)
            w.append_data(np.asarray(im))
    w.close()


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--ckpt"); a.add_argument("--render", help="only make the video from a saved _motion.npz"); a.add_argument("--engine", choices=["warp", "cpu"], default="warp"); a.add_argument("--device")
    a.add_argument("--trials", type=int, default=128, help="per command"); a.add_argument("--seconds", type=float, default=10); a.add_argument("--test", nargs="*", default=["mild", "hard"], choices=list(TEST)); a.add_argument("--seed", type=int, default=100)
    a.add_argument("--onnx", help="drive the robot with this exported file instead of the checkpoint's network"); a.add_argument("--video"); a.add_argument("--video-cases", nargs="*", default=["stand", "forward 0.3", "forward 0.6"]); a.add_argument("--note", default=""); a.add_argument("--threads", type=int, default=2); a.add_argument("--out")
    a = a.parse_args()
    if a.render: z = np.load(a.render); render(a.video or "out.mp4", [(str(c), z[f"q{i}"]) for i, c in enumerate(z["captions"])]); raise SystemExit
    if not a.ckpt: raise SystemExit("--ckpt is needed")
    dev = torch.device(a.device or ("cuda:0" if a.engine == "warp" and torch.cuda.is_available() else "cpu")); torch.set_num_threads(a.threads); res = {}; tracks = []
    for test in a.test:
        N = a.trials; env, net, tr, ck = load(a.ckpt, dev, N * len(CASES), test, a.seed, a.engine, a.threads); cm = torch.tensor([c[1:] for c in CASES], dtype=torch.float32, device=dev).repeat_interleave(N, 0); act = net.mean
        if a.onnx:
            import onnxruntime as ort; s = ort.InferenceSession(a.onnx, providers=["CPUExecutionProvider"]); act = lambda o: torch.as_tensor(np.concatenate([s.run(["action"], {"obs": x[None]})[0] for x in o.cpu().numpy()]), device=dev)
        x = play(env, act, cm, a.seconds, keep=bool(a.video) and test == a.test[0]); R = env.R; res[test] = {}
        print(f"\n== test: {test}, {N} trials of {a.seconds:.0f} s per command, seed {a.seed}, checkpoint at iteration {ck['iter']} ({ck['steps']/1e6:.1f} M steps, {ck['hours']:.2f} h)")
        print(f"{'command':14s}{'stayed up':>12s}{'WALKED':>10s}{'median time up':>16s}{'mean speed':>24s}{'steps/s':>9s}  hottest joint (rms / continuous)")
        for i, (name, cx, cy, cw) in enumerate(CASES):
            sl = slice(i * N, (i + 1) * N); al, li, v, st = (x[k][sl] for k in ("alive", "life", "vel", "steps")); c = torch.tensor([cx, cy, cw]); rate = st / li.clamp(min=.1)
            walked = al & ((v @ c) >= .5 * float(c @ c)) & (rate >= 1) if name != "stand" else None
            seen = tr.vx[0] - .01 <= cx <= tr.vx[1] + .01 and abs(cy) <= tr.vy + .01 and abs(cw) <= tr.wz + .01
            live = li > 2; hv = (v * live[:, None]).sum(0) / live.sum().clamp(min=1); rms = x["rms"][sl][al if al.any() else live if live.any() else li >= 0].mean(0).numpy(); ratio = rms / R.cont; j = int(ratio.argmax())
            res[test][name] = dict(trials=N, stayed_up=int(al.sum()), walked=None if walked is None else int(walked.sum()), median_s=float(li.median()), min_s=float(li.min()), mean_velocity=[float(z) for z in hv], footfalls_per_s=float(rate.mean()), in_training_range=bool(seen),
                                   rms_Nm={R.names[k]: round(float(rms[k]), 1) for k in range(R.n)}, peak_Nm={R.names[k]: round(float(x["peak"][sl][:, k].max()), 1) for k in range(R.n)}, over_continuous=[R.names[k] for k in range(R.n) if ratio[k] > 1])
            print(f"{name:14s}{int(al.sum()):7d}/{N:<4d}{('-' if walked is None else '%d/%d' % (int(walked.sum()), N)):>10s}{float(li.median()):14.1f} s{'  x %+.2f y %+.2f turn %+.2f' % tuple(hv.tolist()):>24s}{float(rate.mean()):8.1f}   {R.names[j]} {rms[j]:.0f}/{R.cont[j]:.0f} Nm{'' if seen else '   (command outside the trained range)'}")
            if a.video and test == a.test[0] and name in a.video_cases:
                order = torch.argsort(li, stable=True); k = int(order[(N - 1) // 2]); end = min(len(x["path"]), int(float(li[k]) / PDT) + 60); tracks.append((f"{a.note}\ncommand: {name}, trial with the median time up ({'stayed up' if al[k] else 'fell at %.1f s' % float(li[k])})\n", x["path"][:end, i * N + k]))
    if a.out: json.dump(dict(checkpoint=a.ckpt, seconds=a.seconds, seed=a.seed, results=res), open(a.out, "w"), indent=1)
    if a.video:
        try: render(a.video, tracks); print("video:", a.video)
        except Exception as e:                                   # no EGL on this machine: keep the motion, render it elsewhere
            f = a.video.rsplit(".", 1)[0] + "_motion.npz"; np.savez_compressed(f, captions=np.array([c for c, _ in tracks]), **{f"q{i}": q.astype(np.float32) for i, (_, q) in enumerate(tracks)})
            print(f"no video here ({type(e).__name__}: {str(e).splitlines()[0][:90] if str(e) else ''}); motion saved in {f}, on another machine: python eval.py --render {f} --video out.mp4")
