#!/usr/bin/env python3
"""Score a cup policy on ordinary MuJoCo (not the engine it was trained on), next to playing the plan back without a policy.

    python eval_cup.py --ckpt runs/cup1/latest.pt --trials 256
"""
import argparse, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def work(a):
    ck, seed, n, level, off, blind = a; import torch; torch.set_num_threads(1)
    from walk.cfg import Cfg
    from walk.cup import CupEnv
    from walk.ppo import Policy
    cfg = Cfg(); net = None
    if ck: s = torch.load(ck, map_location="cpu", weights_only=True); cfg.update(s["cfg"])
    cfg.envs, cfg.seed, cfg.cup_off = n, 90000 + seed, off / max(level, 1e-6); env = CupEnv(cfg, "cpu", "cpu"); env.level = level; env.reset(torch.arange(n)); env.hold[:] = 5
    if ck and not blind: net = Policy(env.obs_dim, env.priv_dim, env.na, cfg.hidden, cfg.std0); net.load_state_dict(s["net"]); net.eval()
    ok = torch.zeros(n); lost = torch.zeros(n, dtype=torch.bool); err = torch.zeros(n)
    with torch.no_grad():
        for i in range(env.len + 5):
            act = net.mean(env.observe()[0]) if net else torch.zeros(n, env.na); _, l, late = env.step(act); lost |= l; err = torch.where(late, env.lin_err, err); ok = torch.maximum(ok, env.done_ok)
    return [(bool(o and not l), float(e)) for o, l, e in zip(ok, lost, err)]


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--ckpt"); p.add_argument("--trials", type=int, default=256); p.add_argument("--jobs", type=int, default=min(32, os.cpu_count() or 1)); p.add_argument("--out"); p = p.parse_args(); out = []
    with mp.get_context("spawn").Pool(p.jobs) as P:
        for name, level, off in (("nothing disturbed", 1e-6, 0.), ("everything varied, cup within 1 cm", 1., .01), ("everything varied, cup within 2.5 cm", 1., .025), ("everything varied, cup within 4 cm", 1., .04)):
            for blind in ([True, False] if p.ckpt else [True]):
                r = sum(P.map(work, [(p.ckpt, i, 4, level, off, blind) for i in range(p.trials // 4)]), []); ok = sum(x[0] for x in r); e = sorted(x[1] for x in r if x[0]); row = dict(test=name, policy=not blind, placed=ok, of=len(r), median_error_mm=round(1000 * e[len(e) // 2], 1) if e else None); out.append(row); print(row, flush=True)
    if p.out: json.dump(out, open(p.out, "w"), indent=1)
