#!/usr/bin/env python3
"""Train velocity-command walking.

    python train.py --run runs/walk1                                  # one GPU
    python -m torch.distributed.run --standalone --nproc-per-node=4 train.py --run runs/walk1    # several GPUs on one machine
    python train.py --engine cpu --set envs=128 --minutes 2 --run runs/try   # no GPU, for a check only

Run the same command again and it goes on from the last checkpoint. Logs are plain: runs/walk1/log.txt and log.csv.
"""
import math, argparse, csv, glob, json, os, platform, shutil, signal, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch, torch.distributed as dist
from walk.cfg import Cfg
from walk.cool import Cool
from walk.env import Env, PDT
from walk.ppo import Policy, gae, update

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--run", default="runs/walk"); a.add_argument("--engine", choices=["warp", "cpu"], default="warp"); a.add_argument("--device", default=None)
    a.add_argument("--minutes", type=float, default=0, help="stop after this much time in this call (0 = no limit)"); a.add_argument("--threads", type=int, default=2)
    a.add_argument("--init", help="start a new run from the network of this checkpoint"); a.add_argument("--new-std", action="store_true", help="with --init: exploration starts again at std0"); a.add_argument("--warm", type=int, default=15, help="with --init: first updates that teach only the value estimate"); a.add_argument("--save-every", type=int, default=100); a.add_argument("--keep", type=int, default=5, help="numbered checkpoints to keep, older ones are deleted"); a.add_argument("--fresh", action="store_true", help="refuse to go on from an old checkpoint"); a.add_argument("--max-temp", type=float, default=86, help="save and end with exit code 75 when the card reaches this many degrees C; job.sh goes on after it has cooled (0 = never)"); a.add_argument("--set", nargs="*", default=[], dest="over")
    a = a.parse_args(); t_start = time.time()
    world, rank, local = (int(os.environ.get(k, d)) for k, d in (("WORLD_SIZE", 1), ("RANK", 0), ("LOCAL_RANK", 0)))
    dev = torch.device(a.device or (f"cuda:{local}" if a.engine == "warp" and torch.cuda.is_available() else "cpu")); torch.set_num_threads(a.threads)
    if a.engine == "warp" and dev.type == "cpu" and a.device != "cpu": raise SystemExit("STOP: PyTorch sees no CUDA card. Check nvidia-smi and the driver, or use --engine cpu for a check without a GPU")
    if dev.type == "cuda": torch.cuda.set_device(dev); torch.set_float32_matmul_precision("high")
    if world > 1: dist.init_process_group("nccl" if dev.type == "cuda" else "gloo")
    main = rank == 0; os.makedirs(a.run, exist_ok=True); last = os.path.join(a.run, "latest.pt"); ck = None
    if os.path.exists(last):
        if a.fresh: raise SystemExit(f"{last} exists; choose another --run")
        ck = torch.load(last, map_location=dev, weights_only=True)
    cfg = Cfg()
    if ck: cfg.update(ck["cfg"])
    cfg.update(a.over); torch.manual_seed(cfg.seed + rank); Task = Env
    if cfg.task == "body": from walk.body import BodyEnv as Task
    if cfg.task == "cup": from walk.cup import CupEnv as Task; cfg.mirror = False
    if cfg.task == "whole": from walk.whole import WholeEnv as Task; cfg.mirror = False
    env = Task(cfg, dev, a.engine, rank, a.threads)
    net = Policy(env.obs_dim, env.priv_dim, env.na, cfg.hidden, cfg.std0).to(dev); opt = torch.optim.Adam(net.parameters(), lr=cfg.lr); it, steps, lr, used = 0, 0, cfg.lr, 0.
    if ck:
        net.load_state_dict(ck["net"]); opt.load_state_dict(ck["opt"]); it, steps, lr, used, env.level = ck["iter"], ck["steps"], ck["lr"], ck["hours"] * 3600, ck["level"]
        torch.manual_seed(cfg.seed + rank + 7919 * it); env.g.manual_seed(cfg.seed * 1000 + rank + 7919 * it)      # new random numbers after a resume, not the same ones again
    warm = a.warm if a.init else 0
    if a.init and not ck: net.load_state_dict(torch.load(a.init, map_location=dev, weights_only=True)["net"]); net.logstd.data.fill_(math.log(cfg.std0)) if a.new_std else None
    if world > 1:
        for x in list(net.parameters()) + list(net.buffers()): dist.broadcast(x.data, 0)
    gen = torch.Generator(dev); gen.manual_seed(cfg.seed * 77 + rank + it)
    log = open(os.path.join(a.run, "log.txt"), "a") if main and not os.environ.get("WALK_ONE_LOG") else None   # start.sh already sends the screen output there

    def say(s):
        if main: print(s, flush=True)
        if log: log.write(s + "\n"); log.flush()
    if main:
        import mujoco, numpy
        ver = dict(python=platform.python_version(), torch=torch.__version__, mujoco=mujoco.__version__, numpy=numpy.__version__, gpu=torch.cuda.get_device_name(dev) if dev.type == "cuda" else "none", gpus=world)
        if a.engine == "warp": import mujoco_warp, warp; ver.update(mujoco_warp=mujoco_warp.__version__, warp=warp.__version__)
        json.dump(dict(command=" ".join(sys.argv), versions=ver, cfg=cfg.dict(), robot={k: env.R.info[k] for k in ("source_sha256", "cad_version", "total_mass")}), open(os.path.join(a.run, f"run_{it:06d}.json"), "w"), indent=1)
        say(f"# {'continue at iteration %d' % it if ck else 'new run'} | {ver} | envs {cfg.envs} x {world} | command: {' '.join(sys.argv)}")

    def save():
        if not main: return
        s = dict(net=net.state_dict(), opt=opt.state_dict(), iter=it, steps=steps, lr=lr, hours=(used + time.time() - t_start) / 3600, level=env.level, cfg=cfg.dict(), robot_sha=env.R.info["source_sha256"])
        try:
            torch.save(s, last + ".tmp"); os.replace(last + ".tmp", last)
            if it % (5 * a.save_every) == 0:
                shutil.copyfile(last, os.path.join(a.run, f"it_{it:06d}.pt"))
                for old in sorted(glob.glob(os.path.join(a.run, "it_*.pt")))[:-a.keep]: os.remove(old)      # only this run's own numbered checkpoints
        except (OSError, RuntimeError) as e: say(f"# WARNING: checkpoint not saved ({e}); training goes on")
    stop = {"now": False}
    for sig in (signal.SIGTERM, signal.SIGUSR1, signal.SIGINT): signal.signal(sig, lambda *_: stop.update(now=True))

    cool = Cool(a.run, a.max_temp if dev.type == "cuda" else 0, local); hot = False
    T, N = cfg.horizon, cfg.envs; obs, priv = env.observe(); net.no.update(obs); net.np.update(priv); f = lambda *s: torch.zeros(T, N, *s, device=dev)
    B = dict(obs=f(env.obs_dim), priv=f(env.priv_dim), act=f(env.na), mu=f(env.na), logp=f(), val=f()); rew, end = f(), f(); csvf = None
    ep = torch.zeros(N, device=dev); ep_ret = torch.zeros(N, device=dev); smooth = None; falls = late_n = 0
    if cfg.task in ("cup", "whole"):                                                  # spread the robots over the whole motion before learning from them
        with torch.no_grad():
            for _ in range(env.len + 40): _, fell, late = env.step(net.mean(obs) + .1 * torch.randn(N, env.na, device=dev)); env.reset((fell | late).nonzero()[:, 0]); obs, priv = env.observe()
    while it < cfg.iters:
        t0 = time.time(); S = torch.zeros(7, device=dev); terms = {}
        with torch.no_grad():
            sd = net.logstd.clamp(-3.5, .3).exp()
            for t in range(T):
                mu = net.mean(obs); act = mu + sd * torch.randn_like(mu); d = (act - mu) / sd
                B["obs"][t], B["priv"][t], B["act"][t], B["mu"][t], B["val"][t] = obs, priv, act, mu, net.value(priv); B["logp"][t] = (-.5 * d ** 2 - sd.log() - .9189385).sum(1)
                r, fell, late = env.step(act); ep += 1; ep_ret += r; done = fell | late; rr = r
                if late.any(): rr = r + cfg.gamma * net.value(env.observe()[1]) * late
                rew[t], end[t] = rr, done.float()
                S += torch.stack([fell.sum(), late.sum(), (ep * done).sum(), (ep_ret * done).sum(), env.lin_err.mean(), env.heat[:, env.leg].max(1)[0].mean(), r.mean()])
                for k, v in env.terms.items(): terms[k] = terms.get(k, 0) + v.mean()
                ids = done.nonzero()[:, 0]; ep[ids] = 0; ep_ret[ids] = 0; env.reset(ids); obs, priv = env.observe()
            t1 = time.time(); adv, ret = gae(rew, B["val"], net.value(priv), end, cfg.gamma, cfg.lam)
        flat = {k: v.flatten(0, 1) for k, v in B.items()}; flat.update(adv=adv.flatten(), ret=ret.flatten(), std=sd.expand(T * N, -1))
        ob_all, pr_all = flat["obs"], flat["priv"]; held = [p.detach().clone() for p in (*net.pi.parameters(), net.logstd)] if it < warm else None; lr, L = update(net, opt, cfg, flat, env.mirror if cfg.mirror else None, lr, gen)
        if held:                                                                       # the value estimate learns the new task first, the policy stays
            with torch.no_grad(): [p.copy_(h) for p, h in zip((*net.pi.parameters(), net.logstd), held)]
            lr = cfg.lr; [g.update(lr=lr) for g in opt.param_groups]
            if it == warm - 1: opt = torch.optim.Adam(net.parameters(), lr=lr)
        net.no.update(ob_all); net.np.update(pr_all)
        if world > 1: dist.all_reduce(S)
        it += 1; steps += T * N * world; nf, nl, sl, sr, el, ht, rm = S.tolist(); el, ht, rm = (x / T / world for x in (el, ht, rm)); ln = sl / max(nf + nl, 1) * PDT
        # commands get harder once most robots stay up until the end of the episode and follow the command
        q = nl / max(nf + nl, 1); smooth = q if smooth is None else .95 * smooth + .05 * q if nf + nl else smooth
        if smooth > .6 and el < (.22 if cfg.task == "walk" else .26) + .12 * env.level: env.level = min(1., env.level + .004)
        dt = time.time() - t0; row = dict(iter=it, steps=steps, minutes=round((used + time.time() - t_start) / 60, 2), ep_s=round(ln, 2), falls=int(nf), full_episodes=int(nl), ret=round(sr / max(nf + nl, 1), 3), reward=round(rm / PDT, 3), speed_error=round(el, 3), hottest=round(ht, 2),
                      level=round(env.level, 3), std=round(float(sd.mean()), 3), lr=f"{lr:.1e}", kl=round(L[3], 4), value_loss=round(L[1], 3), steps_per_s=int(T * N * world / dt), sim_share=round((t1 - t0) / dt, 2), **{"r_" + k: round(float(v) / T, 4) for k, v in terms.items()})
        if main:
            if csvf is None:
                p = os.path.join(a.run, "log.csv"); new = not os.path.exists(p); csvf = open(p, "a", newline=""); W = csv.DictWriter(csvf, list(row)); new and W.writeheader()
            W.writerow(row); csvf.flush()
            if it % 10 == 0 or it <= 3:
                mem = f" gpu_mem {torch.cuda.max_memory_reserved(dev)/2**30:.1f}GB(torch)" if dev.type == "cuda" else ""
                say(f"it {it:5d} | {row['minutes']:7.1f} min | {steps/1e6:8.2f} M steps | episode {ln:5.2f} s | falls {int(nf):5d} full {int(nl):4d} | reward {rm/PDT:5.2f} | speed err {el:.2f} m/s | level {env.level:.2f} | std {row['std']:.2f} kl {L[3]:.3f} lr {lr:.0e} | {row['steps_per_s']} steps/s{mem}")
        hot = cool(it) and it < cfg.iters; flag = torch.tensor([float(hot or stop["now"] or (a.minutes > 0 and time.time() - t_start > a.minutes * 60))], device=dev)
        if world > 1: dist.all_reduce(flag, op=dist.ReduceOp.MAX)
        if it % a.save_every == 0 or flag.item() or it == cfg.iters: save()
        if flag.item(): say(f"# stopped at iteration {it}, checkpoint saved" + (", card too hot" if hot and not stop["now"] else "")); break
    else: say(f"# finished {cfg.iters} iterations"); open(os.path.join(a.run, "DONE"), "w").write(str(it)) if main else None
    if world > 1: dist.destroy_process_group()
    if hot and not stop["now"] and it < cfg.iters: sys.exit(75)
