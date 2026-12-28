"""Proximal policy optimisation, written for this project. Actor sees noisy sensors, critic sees the exact state."""
import torch, torch.distributed as dist, torch.nn as nn


def mlp(i, h, o):
    L = []
    for k in h: L += [nn.Linear(i, k), nn.ELU()]; i = k
    return nn.Sequential(*L, nn.Linear(i, o))


class Norm(nn.Module):
    """running mean and spread of the inputs"""
    def __init__(self, n):
        super().__init__(); self.register_buffer("mean", torch.zeros(n)); self.register_buffer("var", torch.ones(n)); self.register_buffer("count", torch.tensor(1e-2))

    def update(self, x):
        s = torch.cat([torch.tensor([float(len(x))], device=x.device), x.sum(0), (x ** 2).sum(0)])
        if dist.is_initialized(): dist.all_reduce(s)
        n, k = s[0], x.shape[1]; m = s[1:k + 1] / n; v = (s[k + 1:] / n - m ** 2).clamp(min=0); d = m - self.mean; tot = self.count + n
        self.var = (self.var * self.count + v * n + d ** 2 * self.count * n / tot) / tot; self.mean = self.mean + d * n / tot; self.count = torch.clamp(tot, max=5e7)

    def forward(self, x):
        return ((x - self.mean) / (self.var + 1e-4).sqrt()).clamp(-8, 8)


class Policy(nn.Module):
    def __init__(self, obs, priv, act, hidden, std0):
        super().__init__(); self.no, self.np = Norm(obs), Norm(priv); self.pi, self.v = mlp(obs, hidden, act), mlp(priv, hidden, 1); self.logstd = nn.Parameter(torch.full((act,), float(torch.tensor(std0).log())))
        with torch.no_grad(): self.pi[-1].weight *= .01; self.pi[-1].bias.zero_()

    def mean(self, o):
        return self.pi(self.no(o))

    def value(self, p):
        return self.v(self.np(p))[:, 0]

    def dist(self, o):
        return torch.distributions.Normal(self.mean(o), self.logstd.clamp(-3.5, .3).exp(), validate_args=False)


def gae(rew, val, last, stop, gamma, lam):
    adv = torch.zeros_like(rew); g = torch.zeros_like(last)
    for t in reversed(range(len(rew))):
        nv = last if t == len(rew) - 1 else val[t + 1]; k = 1 - stop[t]; g = rew[t] + gamma * nv * k - val[t] + gamma * lam * k * g; adv[t] = g
    return adv, adv + val


def update(net, opt, cfg, B, mirror, lr, gen):
    """B: dict of flat tensors obs, priv, act, logp, adv, ret, val, mu, std. Returns the new learning rate and a few numbers for the log."""
    n = len(B["obs"]); world = dist.get_world_size() if dist.is_initialized() else 1; log = torch.zeros(4, device=B["obs"].device); k = 0; far = 0.; params = [p for p in net.parameters() if p.requires_grad]
    adv = B["adv"]; st = torch.stack([adv.mean(), (adv ** 2).mean()])
    if world > 1: dist.all_reduce(st); st /= world
    B["adv"] = (adv - st[0]) / (st[1] - st[0] ** 2).clamp(min=1e-8).sqrt()
    stop = False
    for _ in range(cfg.epochs):
        if stop: break
        for idx in torch.randperm(n, device=B["obs"].device, generator=gen).chunk(cfg.minibatches):
            o, p, a = B["obs"][idx], B["priv"][idx], B["act"][idx]; old, ad, ret, v0, mu0, sd0 = (B[x][idx] for x in ("logp", "adv", "ret", "val", "mu", "std"))
            if mirror:
                om, pm, am = mirror(o, p, a); o, p, a = torch.cat([o, om]), torch.cat([p, pm]), torch.cat([a, am]); old, ad, ret, v0 = (x.repeat(2) for x in (old, ad, ret, v0))
            d = net.dist(o); lp = d.log_prob(a).sum(1); m = len(idx)
            with torch.no_grad():
                kl = (torch.log(d.stddev[:m] / sd0) + (sd0 ** 2 + (mu0 - d.mean[:m]) ** 2) / (2 * d.variance[:m]) - .5).sum(1).mean()
                if world > 1: dist.all_reduce(kl); kl /= world
            if k and float(kl) > 5 * cfg.kl: stop, far = True, kl; break                 # the policy has moved far enough on this batch
            ratio = (lp - old).clamp(-10, 10).exp(); lpi = -torch.minimum(ad * ratio, ad * ratio.clamp(1 - cfg.clip, 1 + cfg.clip)).mean()
            v = net.value(p); vc = v0 + (v - v0).clamp(-cfg.clip, cfg.clip); lv = torch.maximum((v - ret) ** 2, (vc - ret) ** 2).mean(); ent = d.entropy().sum(1).mean()
            loss = lpi + lv - cfg.entropy * ent; opt.zero_grad(set_to_none=True); loss.backward()
            if world > 1:
                flat = torch.cat([q.grad.reshape(-1) for q in params]); dist.all_reduce(flat); flat /= world; i = 0
                for q in params: q.grad.copy_(flat[i:i + q.numel()].view_as(q)); i += q.numel()
            nn.utils.clip_grad_norm_(params, cfg.grad_clip); opt.step(); far = kl; log += torch.stack([lpi.detach(), lv.detach(), ent.detach(), kl]); k += 1
    x = float(far); lr = max(5e-5, lr / 1.3) if x > 1.5 * cfg.kl else min(cfg.lr_max, lr * 1.2) if x < .7 * cfg.kl else lr     # step size follows how far the policy moved in this update
    for g in opt.param_groups: g["lr"] = lr
    out = (log / k).tolist(); out[3] = x; return lr, out
