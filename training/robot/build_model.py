#!/usr/bin/env python3
"""Build the MuJoCo walking model from the CAD export. One command, safe to rerun:

    python robot/build_model.py                      # robot/cad_links.json -> robot/walk.xml + robot/walk_meta.json
    python robot/build_model.py --cad other.json     # after the CAD has changed

30 body joints move. The hand joints are locked: every hand link is added as fixed mass and inertia
to the wrist_side link of its arm, in the drawn zero pose. Nothing about the robot is typed in here:
masses, inertias, joint origins, axes, limits, torque, speed, reflected inertia and friction are read from the file.
"""
import argparse, hashlib, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FINGERS = ("thumb", "index", "middle", "ring", "little")
# Pairs of bodies that may hit each other while walking. Neighbouring links are left out on purpose.
SELF_PAIRS = [("left_ankle_roll", "right_ankle_roll"), ("left_knee", "right_knee"), ("left_hip_yaw", "right_hip_yaw"),
              ("left_ankle_roll", "right_knee"), ("right_ankle_roll", "left_knee")]
for s in ("left", "right"):
    SELF_PAIRS += [(f"{s}_wrist_side", f"{s}_hip_yaw"), (f"{s}_wrist_yaw", f"{s}_hip_yaw"), (f"{s}_wrist_side", "pelvis"),
                   (f"{s}_elbow", "waist_pitch"), (f"{s}_elbow", "pelvis")]


def is_hand(n):
    return any(f in n for f in FINGERS)


def imat(d):
    return np.array([[d["xx"], d["xy"], d["xz"]], [d["xy"], d["yy"], d["yz"]], [d["xz"], d["yz"], d["zz"]]], float)


def merge(items):
    """items: (mass, com, inertia about com) in one frame -> the same for the lump."""
    m = sum(i[0] for i in items)
    c = sum(i[0] * i[1] for i in items) / m
    I = np.zeros((3, 3))
    for mi, ci, Ii in items:
        r = ci - c
        I += Ii + mi * (r @ r * np.eye(3) - np.outer(r, r))
    return m, c, I


def shape_box(s):
    """Axis-aligned bounds of one CAD collision shape."""
    if s["type"] == "box":
        c, h = np.array(s["center"]), np.array(s["half_size"])
        return c - h, c + h
    if s["type"] == "sphere":
        c = np.array(s["center"]); return c - s["radius"], c + s["radius"]
    a, b = np.array(s["from"]), np.array(s["to"])
    return np.minimum(a, b) - s["radius"], np.maximum(a, b) + s["radius"]


v = lambda a, n=6: " ".join(f"{float(x):.{n}g}" for x in a)


def geom(s, name, cls):
    if s["type"] == "box":
        g = f'type="box" pos="{v(s["center"])}" size="{v(s["half_size"])}"'
    elif s["type"] == "sphere":
        g = f'type="sphere" pos="{v(s["center"])}" size="{s["radius"]:.6g}"'
    else:
        g = f'type="capsule" fromto="{v(s["from"])} {v(s["to"])}" size="{s["radius"]:.6g}"'
    return f'<geom name="{name}" class="{cls}" {g}/>'


def build(cad_path, out):
    raw = open(cad_path, "rb").read()
    D = json.loads(raw)
    L = {l["name"]: l for l in D["links"]}
    J = [j for j in D["joints"] if not is_hand(j["name"])]
    J_all = {j["child"]: j for j in D["joints"]}
    org = {n: np.array(l["frame_origin_at_zero"], float) for n, l in L.items()}
    kids = {}
    for j in J:
        kids.setdefault(j["parent"], []).append(j)

    def body_of(n):                       # which walking link carries this (hand) link
        while is_hand(n):
            n = J_all[n]["parent"]
        return n
    lump, hand_box = {}, {}
    for n, l in L.items():
        b = body_of(n); off = org[n] - org[b]
        lump.setdefault(b, []).append((float(l["mass"]), np.array(l["com"], float) + off, imat(l["inertia_about_com"])))
        if n != b:
            for s in l["collision"]:
                lo, hi = shape_box(s)
                a = hand_box.setdefault(b, [np.full(3, 9.), np.full(3, -9.)])
                a[0] = np.minimum(a[0], lo + off); a[1] = np.maximum(a[1], hi + off)
    root = next(l["name"] for l in D["links"] if l["name"] not in J_all)
    meta, bodies = [], {}
    x = []

    def write(n, ind, pos, jt):
        t = "  " * ind
        x.append(f'{t}<body name="{n}" pos="{v(pos)}">')
        if jt is None:
            x.append(f'{t}  <freejoint name="root"/>')
            x.append(f'{t}  <site name="imu" pos="0 0 0"/>')
        else:
            q = jt["torque_Nm"]; w = jt["speed_rad_s"]
            peak = q.get("peak_3s", q.get("peak"))
            meta.append(dict(name=jt["name"], actuator=jt["actuator"], peak=peak, peak_s=q.get("peak_s", 3), ten_s=q["ten_s"],
                             cont=q["continuous_60C_case"], v0=w["no_load"], v_peak=w["at_peak"], armature=jt["reflected_inertia"],
                             friction=jt["friction_guess_Nm"], lo=float(np.deg2rad(jt["limits_deg"][0])), hi=float(np.deg2rad(jt["limits_deg"][1]))))
            x.append(f'{t}  <joint name="{jt["name"]}" axis="{v(jt["axis"])}" range="{v(jt["limits_deg"])}" armature="{jt["reflected_inertia"]}"/>')
        m, c, I = merge(lump[n]); bodies[n] = m
        x.append(f'{t}  <inertial pos="{v(c)}" mass="{m:.6g}" fullinertia="{v([I[0,0],I[1,1],I[2,2],I[0,1],I[0,2],I[1,2]],8)}"/>')
        foot = n.endswith("ankle_roll")
        for k, s in enumerate(L[n]["collision"]):
            x.append(f"{t}  " + geom(s, f"{n}_{k}", "foot" if foot else "body"))
            if foot:
                c0, h = np.array(s["center"]), np.array(s["half_size"]); side = n.split("_")[0]
                x.append(f'{t}  <site name="{side}_sole" rgba="0 0 0 0" pos="{v([c0[0], c0[1], c0[2]-h[2]])}" size=".005"/>')
                x.append(f'{t}  <site name="{side}_pad" type="box" rgba="0 0 0 0" pos="{v([c0[0], c0[1], c0[2]-h[2]])}" size="{v([h[0]+.01, h[1]+.01, .02])}"/>')
        if n in hand_box:
            lo, hi = hand_box[n]
            x.append(f"{t}  " + geom(dict(type="box", center=(lo + hi) / 2, half_size=(hi - lo) / 2), f"{n}_fingers", "body"))
        for k in kids.get(n, []):
            write(k["child"], ind + 1, k["origin_in_parent"], k)
        x.append(f"{t}</body>")

    write(root, 2, org[root], None)
    geoms = {n: [f"{n}_{k}" for k in range(len(L[n]["collision"]))] + ([f"{n}_fingers"] if n in hand_box else []) for n in bodies}
    pairs = [f'    <pair geom1="{a}" geom2="{b}" condim="1"/>' for p, q in SELF_PAIRS for a in geoms[p] for b in geoms[q]]
    act = [f'    <motor name="{j["name"]}" joint="{j["name"]}" ctrlrange="{-j["peak"]} {j["peak"]}"/>' for j in meta]
    sens = ['    <gyro name="gyro" site="imu"/>', '    <velocimeter name="linvel" site="imu"/>']
    for s in ("left", "right"):
        sens += [f'    <touch name="{s}_touch" site="{s}_pad"/>', f'    <framepos name="{s}_pos" objtype="site" objname="{s}_sole"/>',
                 f'    <framequat name="{s}_quat" objtype="site" objname="{s}_sole"/>', f'    <framelinvel name="{s}_vel" objtype="site" objname="{s}_sole"/>']
    sens += ['    <framequat name="torso_quat" objtype="xbody" objname="waist_pitch"/>', '    <subtreecom name="com" body="%s"/>' % root,
             '    <subtreelinvel name="comvel" body="%s"/>' % root]
    nl = "\n"
    xml = f"""<!-- written by build_model.py from {os.path.basename(cad_path)} (CAD {D.get('cad_version')}, hand {D.get('hand_version')}); do not edit by hand -->
<mujoco model="walk">
  <compiler angle="degree" autolimits="true" boundmass="1e-4"/>
  <option timestep="0.005" integrator="implicitfast" iterations="10" ls_iterations="20" cone="pyramidal"/>
  <size memory="2M"/>
  <statistic center="0 0 .8" extent="2.2"/>
  <visual><map shadowclip="1.5" znear=".02"/><global offwidth="960" offheight="720"/><quality shadowsize="2048"/><headlight ambient=".45 .45 .45" diffuse=".5 .5 .5"/></visual>
  <asset>
    <texture name="grid" type="2d" builtin="checker" rgb1=".86 .87 .88" rgb2=".78 .79 .81" width="300" height="300"/>
    <material name="grid" texture="grid" texrepeat="2 2" texuniform="true"/>
    <texture name="sky" type="skybox" builtin="gradient" rgb1=".93 .94 .96" rgb2=".80 .84 .90" width="64" height="256"/>
  </asset>
  <default>
    <joint limited="true" damping="0.05"/>
    <default class="body"><geom contype="0" conaffinity="1" condim="3" friction="0.6" rgba=".30 .32 .36 1"/></default>
    <default class="foot"><geom contype="0" conaffinity="1" condim="3" friction="0.8" priority="1" rgba=".12 .13 .15 1"/></default>
  </default>
  <worldbody>
    <light name="sun" mode="trackcom" pos="1.5 -2 4" dir="-.35 .45 -1" directional="true"/>
    <geom name="floor" type="plane" size="0 0 .05" contype="1" conaffinity="0" material="grid" friction="0.8"/>
    <camera name="side" mode="trackcom" pos="1.3 -2.7 .95" xyaxes=".9 .433 0 .01 -.02 1"/>
{nl.join(x)}
  </worldbody>
  <contact>
{nl.join(pairs)}
  </contact>
  <actuator>
{nl.join(act)}
  </actuator>
  <sensor>
{nl.join(sens)}
  </sensor>
</mujoco>
"""
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "walk.xml"), "w").write(xml)
    # the same robot with a low bar and a thin plate that the training puts in its way (mocap: placed by the program, immovable for the robot)
    props = """    <body name="bar" mocap="true" pos="0 0 -3"><geom name="bar" type="box" size=".36 .32 .035" contype="1" conaffinity="0" friction="0.5"/></body>
    <body name="plate" mocap="true" pos="0 0 -3"><geom name="plate" type="box" size=".30 .45 .06" contype="1" conaffinity="0" friction="0.8"/></body>
  </worldbody>"""
    open(os.path.join(out, "reach.xml"), "w").write(xml.replace("  </worldbody>", props).replace('model="walk"', 'model="reach"'))
    info = dict(source=os.path.basename(cad_path), source_sha256=hashlib.sha256(raw).hexdigest(), cad_version=D.get("cad_version"),
                hand_version=D.get("hand_version"), total_mass=sum(bodies.values()), cad_total_mass=D["total_mass"], stand_height=float(org[root][2]),
                open_points=D.get("open_points"), joints=meta)
    json.dump(info, open(os.path.join(out, "walk_meta.json"), "w"), indent=1, ensure_ascii=False)
    return D, L, org, info


def verify(D, L, org, info, out):
    """Compare what MuJoCo compiled with the CAD file. Raises when something does not match."""
    import mujoco
    m = mujoco.MjModel.from_xml_path(os.path.join(out, "walk.xml")); d = mujoco.MjData(m)
    d.qpos[:3] = [0, 0, info["stand_height"]]; mujoco.mj_forward(m, d)
    mass = m.body_subtreemass[1]
    perr = max(np.abs(d.body(n).xpos - o).max() for n, o in org.items() if not is_hand(n))
    com = sum(l["mass"] * (org[n] + np.array(l["com"])) for n, l in L.items()) / sum(l["mass"] for l in L.values())
    cerr = np.abs(com - d.subtree_com[1]).max()
    sole = min(d.site(f"{s}_sole").xpos[2] for s in ("left", "right"))
    print(f"mass {mass:.3f} kg (CAD {D['total_mass']:.3f}), joints {m.nu}, bodies {m.nbody-1}, geoms {m.ngeom}, self-contact pairs {m.npair}")
    print(f"link origins max error {perr*1000:.3f} mm, centre of mass max error {cerr*1000:.3f} mm, sole height at zero pose {sole*1000:.2f} mm")
    print("contacts at zero pose:", sorted({tuple(m.geom(g).name for g in c.geom) for c in d.contact}))
    assert m.nu == len(info["joints"]) and all(m.joint(i + 1).name == j["name"] for i, j in enumerate(info["joints"])), "joint order"
    assert abs(mass - D["total_mass"]) < .01 and perr < 1e-4 and cerr < 1e-4 and abs(sole) < 2e-3, "model does not match the CAD file"
    print("OK")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--cad", default=os.path.join(HERE, "cad_links.json")); a.add_argument("--out", default=HERE)
    a = a.parse_args()
    verify(*build(a.cad, a.out), a.out)
