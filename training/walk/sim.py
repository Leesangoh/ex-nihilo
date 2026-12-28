"""Many copies of the robot stepped together. Two engines behind one small interface:

  cpu   MuJoCo with a thread pool (mujoco.rollout)   for this check on a laptop or a login node
  warp  mujoco-warp on a CUDA card (or its slow CPU mode, used only to test this code path)

step(ctrl) moves every world by one 5 ms step. qpos, qvel and sens are torch tensors on the training device.
sens holds the sensor values computed at the start of that step.
"""
import mujoco, numpy as np, torch


def sample_models(m, n, rng, dr):
    """per-world body mass, centre of mass, reflected inertia and sole friction; world 0..n-1 keep theirs for the whole run"""
    mass = np.repeat(m.body_mass[None], n, 0); ipos = np.repeat(m.body_ipos[None], n, 0); arm = np.repeat(m.dof_armature[None], n, 0); fr = np.repeat(m.geom_friction[None], n, 0)
    if dr > 0:
        mass *= 1 + dr * rng.uniform(-.05, .05, mass.shape); tr = m.body("waist_pitch").id
        mass[:, tr] += dr * rng.uniform(-1.5, 4, n)                                    # battery, wiring or something carried
        for b, r in ((tr, (.03, .02, .04)), (m.body("pelvis").id, (.02, .02, .02))): ipos[:, b] += dr * rng.uniform(-1, 1, (n, 3)) * np.array(r)
        arm *= 1 + dr * rng.uniform(-.15, .15, arm.shape)
        for g in range(m.ngeom):
            if m.geom(g).name.endswith("ankle_roll_0"): fr[:, g, 0] = 0.8 + dr * (rng.uniform(.35, 1.2, n) - .8)
    return dict(body_mass=mass, body_ipos=ipos, dof_armature=arm, geom_friction=fr)


class CpuSim:
    def __init__(self, xml, n, device, params, threads=2):
        from mujoco import rollout
        self.m = mujoco.MjModel.from_xml_path(xml); self.n, self.dev = n, device; self.models = []
        for i in range(n):
            c = mujoco.MjModel.from_xml_path(xml) if i == 0 else __import__("copy").copy(self.m)
            I = params["body_mass"][i] / np.maximum(self.m.body_mass, 1e-9); c.body_inertia[:] = self.m.body_inertia * I[:, None]
            for k, v in params.items(): getattr(c, k)[:] = v[i]
            mujoco.mj_setConst(c, mujoco.MjData(c)); self.models.append(c)
        self.data = [mujoco.MjData(self.m) for _ in range(threads)]; self.pool = rollout.Rollout(nthread=threads)
        self.nq, self.nv = self.m.nq, self.m.nv; self.ns = mujoco.mj_stateSize(self.m, mujoco.mjtState.mjSTATE_FULLPHYSICS)
        self.st = np.zeros((n, self.ns)); self.warm = np.zeros((n, self.nv)); self.o1 = np.zeros((n, 1, self.ns)); self.o2 = np.zeros((n, 1, self.m.nsensordata))
        assert self.ns == 1 + self.nq + self.nv
        self._pull()

    def _pull(self):
        f = lambda a: torch.as_tensor(a, dtype=torch.float32, device=self.dev)
        self.qpos, self.qvel, self.sens = f(self.st[:, 1:1 + self.nq]), f(self.st[:, 1 + self.nq:]), f(self.o2[:, 0])

    def set_state(self, ids, qpos, qvel):
        i = ids.cpu().numpy(); self.st[i, 0] = 0; self.st[i, 1:1 + self.nq] = qpos.cpu().numpy(); self.st[i, 1 + self.nq:] = qvel.cpu().numpy(); self._pull()

    def step(self, ctrl):
        self.pool.rollout(self.models, self.data, self.st, ctrl.double().cpu().numpy()[:, None], nstep=1, state=self.o1, sensordata=self.o2, skip_checks=False)
        self.st[:] = self.o1[:, 0]; bad = ~np.isfinite(self.st).all(1)
        if bad.any(): self.st[bad, 3] = -1; self.st[bad] = np.nan_to_num(self.st[bad])
        self._pull()


class WarpSim:
    def __init__(self, xml, n, device, params, nconmax=24, njmax=110):
        import warp as wp, mujoco_warp as mjw
        wp.config.quiet = True; wp.init(); self.wp, self.mjw = wp, mjw; self.wdev = str(device) if "cuda" in str(device) else "cpu"
        self.m = mujoco.MjModel.from_xml_path(xml); self.n, self.dev = n, device; self.nq, self.nv = self.m.nq, self.m.nv
        with wp.ScopedDevice(self.wdev):
            fields = list(params) + ["body_inertia", "body_subtreemass", "body_invweight0", "dof_invweight0", "actuator_acc0"]
            self.wm = mjw.put_model(self.m, batch_sizes={k: n for k in fields}); self.wd = mjw.make_data(self.m, nworld=n, nconmax=nconmax, njmax=njmax)
            # these two limits are hit now and then without harm (measured, see NOTES); warnings about missing room for contacts or constraints stay on
            self.wm.opt.warn_overflow &= ~int(mjw.OverflowType.LS_ITERATIONS | mjw.OverflowType.ITERATIONS)
            for k, v in params.items(): self._t(getattr(self.wm, k)).copy_(torch.as_tensor(v, dtype=torch.float32, device=device).reshape(self._t(getattr(self.wm, k)).shape))
            s = torch.as_tensor(params["body_mass"] / np.maximum(self.m.body_mass, 1e-9), dtype=torch.float32, device=device); self._t(self.wm.body_inertia).mul_(s[..., None])
            self.wd.qpos.fill_(0.); self._t(self.wd.qpos)[:] = torch.as_tensor(self.m.qpos0, dtype=torch.float32, device=device); mjw.set_const(self.wm, self.wd)
        # PyTorch and Warp share one CUDA stream, so neither reads what the other has not finished writing
        # (PyTorch moves to Warp's stream: Warp cannot take over PyTorch's default one, its handle is 0)
        if self.wdev != "cpu": torch.cuda.set_stream(wp.stream_to_torch(wp.get_stream(self.wdev)))
        self.graph = None
        try:                                    # record one step once and replay it: hundreds of kernel launches become one call
            with wp.ScopedDevice(self.wdev):
                mjw.step(self.wm, self.wd)      # loads and compiles everything first
                with wp.ScopedCapture() as cap: mjw.step(self.wm, self.wd)
            self.graph = cap.graph
        except Exception as e: print(f"NOTE: step not recorded as a graph ({type(e).__name__}: {str(e)[:120]}); it runs, but slower", flush=True)
        self.qpos, self.qvel, self.sens, self.ctrl, self.warm = (self._t(x) for x in (self.wd.qpos, self.wd.qvel, self.wd.sensordata, self.wd.ctrl, self.wd.qacc_warmstart))

    def _t(self, a):
        return self.wp.to_torch(a)

    def set_mocap(self, ids, pos, k=0): self._t(self.wd.mocap_pos)[ids, k] = pos

    def set_state(self, ids, qpos, qvel):
        self.qpos[ids] = qpos; self.qvel[ids] = qvel; self.warm[ids] = 0

    def step(self, ctrl):
        self.ctrl.copy_(ctrl)
        with self.wp.ScopedDevice(self.wdev):
            if self.graph is None: self.mjw.step(self.wm, self.wd)
            else: self.wp.capture_launch(self.graph)
        bad = ~(torch.isfinite(self.qpos).all(1) & torch.isfinite(self.qvel).all(1))
        # a world that blew up is put on the floor, so that the task code sees a fall and resets it; no Python branch, so no GPU sync
        b = bad[:, None]; self.qpos.copy_(torch.where(b, torch.nan_to_num(self.qpos) * 0 - 1, self.qpos)); self.qvel.copy_(torch.where(b, torch.zeros_like(self.qvel), self.qvel)); self.warm.copy_(torch.where(b, torch.zeros_like(self.warm), self.warm))


def make_sim(kind, xml, n, device, params, **k):
    return CpuSim(xml, n, device, params, threads=k.get("threads", 2)) if kind == "cpu" else WarpSim(xml, n, device, params)
