#!/usr/bin/env python3
"""Copies the trained networks out of the training files (needs torch) into plain arrays: nets/*.npz. The robot computer needs numpy only."""
import json, os, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(H, "nets"), exist_ok=True)
for n in ("balance", "cup", "plate"):
    k = torch.load(os.path.join(H, "..", "policies", n + ".pt"), map_location="cpu", weights_only=True); s = k["net"]; o = dict(mean=s["no.mean"].numpy(), scale=(1 / (s["no.var"] + 1e-4).sqrt()).numpy()); L = sorted({int(a.split(".")[1]) for a in s if a.startswith("pi.")})
    for i, l in enumerate(L): o[f"W{i}"], o[f"b{i}"] = s[f"pi.{l}.weight"].numpy(), s[f"pi.{l}.bias"].numpy()
    o["cfg"] = np.array([k["cfg"].get(a, 0.) for a in ("period", "swing", "gait_ff", "cup_arm", "cup_hand")]); np.savez_compressed(os.path.join(H, "nets", n + ".npz"), **o); print(n, [o[f"W{i}"].shape for i in range(len(L))])
