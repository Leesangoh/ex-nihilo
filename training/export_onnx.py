#!/usr/bin/env python3
"""Checkpoint -> one ONNX file with everything the robot computer needs, checked against the original network.

    python export_onnx.py --ckpt runs/walk1/latest.pt --out walk.onnx

input   obs     [1, 3 x frame]   the last three sensor frames, newest first (layout in walk.json)
output  target  [1, 30]          joint position targets in rad, to be held by the joint springs (gains in walk.json)
        action  [1, 17]          raw action, fed back into the next frame
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import logging; logging.disable(logging.WARNING)
import numpy as np, onnx, onnxruntime as ort, torch
from walk.cfg import Cfg
from walk.env import HIST, PDT, gait_reference
from walk.ppo import Policy
from walk.robot import Robot


class Deploy(torch.nn.Module):
    def __init__(self, net, cfg, R):
        super().__init__(); self.no, self.pi, self.cfg, self.R = net.no, net.pi, cfg, R; f = lambda x: torch.tensor(np.asarray(x), dtype=torch.float32)
        self.register_buffer("q0", f(R.q0)); self.register_buffer("lo", f(R.lo)); self.register_buffer("hi", f(R.hi)); M = np.zeros((R.na, R.n)); M[np.arange(R.na), R.act] = R.act_scale; self.register_buffer("M", f(M))

    def forward(self, obs):
        a = self.pi(self.no(obs)).clamp(-6, 6); ref, _ = gait_reference(self.R, self.cfg, obs[:, 9:11]); return torch.minimum(torch.maximum(self.q0 + ref + a @ self.M, self.lo), self.hi), a


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("--ckpt", required=True); a.add_argument("--out", default="walk.onnx"); a = a.parse_args()
    ck = torch.load(a.ckpt, map_location="cpu", weights_only=True); cfg = Cfg().update(ck["cfg"]); R = Robot(); no, npv = len(ck["net"]["no.mean"]), len(ck["net"]["np.mean"]); net = Policy(no, npv, R.na, cfg.hidden, cfg.std0); net.load_state_dict(ck["net"]); d = Deploy(net, cfg, R).eval()
    # no fake values for the clock here: any input works, the comparison below uses random ones
    torch.onnx.export(d, (torch.zeros(1, no),), a.out, input_names=["obs"], output_names=["target", "action"], opset_version=18, dynamo=True, external_data=False, verbose=False); onnx.checker.check_model(onnx.load(a.out))
    s = ort.InferenceSession(a.out, providers=["CPUExecutionProvider"]); x = torch.randn(200, no); e = 0.
    for i in range(200):
        with torch.no_grad(): t = d(x[i:i + 1])
        o = s.run(None, {"obs": x[i:i + 1].numpy()}); e = max(e, *(float(np.abs(p.numpy() - q).max()) for p, q in zip(t, o)))
    assert e < 1e-4, f"ONNX differs from the network by {e}"
    seen = [n for n in R.names if not ("wrist" in n or "neck" in n)]; F = no // HIST
    info = dict(iteration=ck["iter"], robot_sha256=ck["robot_sha"], rate_hz=round(1 / PDT), joint_loop_hz=200, frame=[["gyro x y z, body frame, rad/s, times 0.25", 3], ["gravity direction in the body frame", 3], ["command vx vy m/s, turn rad/s", 3], ["sin and cos of the gait clock, both 0 while standing", 2], ["joint angle minus default, rad", seen], ["joint speed rad/s, times 0.05", seen], ["last action", R.act_names]],
                frame_size=F, frames=HIST, gait_period_s=cfg.period, joints=[dict(name=n, default=float(R.q0[i]), kp=float(R.kp[i]), kd=float(R.kd[i]), peak_Nm=float(R.peak[i])) for i, n in enumerate(R.names)])
    json.dump(info, open(a.out.rsplit(".", 1)[0] + ".json", "w"), indent=1); print(f"wrote {a.out}, largest difference from the network over 200 random inputs {e:.1e}")
