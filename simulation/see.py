"""Renders what the two head cameras would see, with the printed markers on bench and dish, and feeds it to computer/camera.py."""
import os; os.environ.setdefault("MUJOCO_GL", "egl")
import math, tempfile
import cv2, mujoco, numpy as np
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "computer")); import camera as C
from whole_robot import ROBOT, JOINTS


def model(xml):
    s = mujoco.MjSpec.from_file(os.path.join(ROBOT, xml)); tmp = tempfile.mkdtemp(); used = {"cup": "cup", "plate": "cup", "bench": None}; job = "plate" if "plate" in xml else "cup"
    s.visual.global_.offwidth, s.visual.global_.offheight = C.W, C.HGT; s.visual.map.znear = .003; s.visual.quality.offsamples = 8
    for i, (thing, c) in C.MARKS.items():
        if thing not in ("bench", job) + (("stand",) if job == "plate" else ()): continue
        size = np.linalg.norm(c[1] - c[0]); g = cv2.aruco.generateImageMarker(C.DICT, i, 240); img = np.full((320, 320), 255, np.uint8); img[40:280, 40:280] = g; f = os.path.join(tmp, f"m{i}.png"); cv2.imwrite(f, cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)); s.add_texture(name=f"t{i}", type=mujoco.mjtTexture.mjTEXTURE_2D, file=f)
        m = s.add_material(name=f"m{i}"); m.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = f"t{i}"; m.specular = 0; m.shininess = 0; m.emission = .15; m.rgba = [.62, .62, .62, 1]
        x = (c[1] - c[0]) / size; y = (c[0] - c[3]) / size; z = np.cross(x, y); q = np.zeros(4); mujoco.mju_mat2Quat(q, np.stack([x, y, z], 1).ravel()); mid = c.mean(0); h = size / 2 * 320 / 240; k = f"k{i}"; mesh = s.add_mesh(name=k)
        v = [[-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0], [0, 0, -.0002]]; mesh.uservert = np.array(v).ravel(); mesh.userface = [0, 1, 2, 0, 2, 3, 1, 0, 4, 2, 1, 4, 3, 2, 4, 0, 3, 4]; mesh.usertexcoord = np.array([[0, 1], [1, 1], [1, 0], [0, 0], [.5, .5]], float).ravel(); mesh.userfacetexcoord = mesh.userface
        b = s.worldbody if thing == "bench" else s.body("stand") if thing == "stand" else s.body("cup"); b.add_geom(type=mujoco.mjtGeom.mjGEOM_MESH, meshname=k, material=f"m{i}", pos=mid, quat=q, contype=0, conaffinity=0, mass=0, group=0)
    t = s.body("neck_yaw")
    for k, p in enumerate(C.CAMS):
        R = np.stack([C.RC[:, 0], -C.RC[:, 1], -C.RC[:, 2]], 1); q = np.zeros(4); mujoco.mju_mat2Quat(q, R.ravel()); t.add_camera(name=f"head{k}", pos=p, quat=q, fovy=2 * math.degrees(math.atan(C.HGT / 2 / C.F)))
    s.worldbody.add_light(pos=[-.3, .6, 2.6], dir=[.2, -.2, -1], diffuse=[.5, .5, .5]); return s.compile()


class Eye:
    """the renderer keeps its own copy of the room and takes over the positions"""
    def __init__(self, room, xml, seed=0):
        self.R = room; m = self.m = model(xml); self.d = mujoco.MjData(m); self.r = mujoco.Renderer(m, C.HGT, C.W); self.rng = np.random.default_rng(seed); o = mujoco.MjvOption(); o.geomgroup[:] = 1; self.o = o; head = m.body("neck_yaw").id
        for g in range(m.ngeom):
            if m.geom_bodyid[g] == head: m.geom_rgba[g, 3] = 0
    def grab(self):
        d = self.d; d.qpos[:] = self.R.d.qpos
        if self.m.nmocap: d.mocap_pos[:] = self.R.d.mocap_pos
        mujoco.mj_forward(self.m, d); o = []
        for k in (0, 1): self.r.update_scene(d, f"head{k}", self.o); g = cv2.cvtColor(self.r.render(), cv2.COLOR_RGB2GRAY); g = cv2.GaussianBlur(g, (0, 0), .7).astype(float) + self.rng.normal(0, 3, g.shape); o.append(np.clip(g, 0, 255).astype(np.uint8))
        return o


def Camera(room, seed=0):
    plate = any(room.m.body(b).name == "stand" for b in range(room.m.nbody)); return C.Camera(Eye(room, "whole_plate.xml" if plate else "whole.xml", seed).grab, "plate" if plate else "cup")
