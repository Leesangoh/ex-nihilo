"""blender -b -P film.py -- SHOT OUT [--frames a b step] [--res 50] [--spp 96]"""
import bpy, bmesh, glob, json, math, sys, os, argparse, random
import numpy as np
from mathutils import Matrix, Quaternion, Vector
A = argparse.ArgumentParser(); A.add_argument('shot'); A.add_argument('out'); A.add_argument('--frames', type=int, nargs=3); A.add_argument('--res', type=int, default=100); A.add_argument('--spp', type=int, default=96); A.add_argument('--stills', action='store_true'); A.add_argument('--cup', type=int); A.add_argument('--start', type=int, default=100); A.add_argument('--expo', type=float, default=1.0)
a = A.parse_args(sys.argv[sys.argv.index('--') + 1:]); HERE = os.path.dirname(os.path.abspath(__file__)); T = lambda f: os.path.join(HERE, 'tex', f)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = json.load(open(HERE + '/motion.json')); NB = len(M['bodies']); mo = np.fromfile(HERE + '/motion.bin', np.float32).reshape(len(M['robots']), M['frames'], NB, 7); ST = json.load(open(HERE + '/station.json')); random.seed(4); EXPO = a.expo
lin = lambda h: tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1.,)

# ---------- materials
def mat(name, color='#ffffff', rough=.5, metal=0., coat=0., **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = k.get('coat_rough', .08)
    if 'sheen' in k: b.inputs['Sheen Weight'].default_value = k['sheen']; b.inputs['Sheen Roughness'].default_value = .5
    if 'aniso' in k: b.inputs['Anisotropic'].default_value = k['aniso']
    if 'sss' in k: b.inputs['Subsurface Weight'].default_value = k['sss']; b.inputs['Subsurface Radius'].default_value = (.004, .003, .002); b.inputs['Subsurface Scale'].default_value = .5
    return m, m.node_tree.nodes, m.node_tree.links, b
def noise_rough(N, L, b, scale, lo, hi, bump=0., detail=4):
    c = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L.new(c.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi; r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; L.new(n.outputs['Fac'], r.inputs['Value']); L.new(r.outputs['Result'], b.inputs['Roughness'])
    if bump: u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .0004; L.new(n.outputs['Fac'], u.inputs['Height']); L.new(u.outputs['Normal'], b.inputs['Normal'])
def pbr(name, tex, size, tint=None, bump=1., rough=(0., 1.), sat=1., val=1., coat=0.):
    m, N, L, b = mat(name, coat=coat); c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; oi = N.new('ShaderNodeObjectInfo'); L.new(c.outputs['Object'], mp.inputs['Vector']); L.new(oi.outputs['Random'], mp.inputs['Location'])
    def img(s, data): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T(f'{tex}_{s}.jpg'), check_existing=True); t.projection = 'BOX'; t.projection_blend = .15; t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L.new(mp.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
    d = img('diff', False); h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(d, h.inputs['Color']); d = h.outputs['Color']
    if tint: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1.; L.new(d, x.inputs[6]); x.inputs[7].default_value = lin(tint); d = x.outputs[2]
    L.new(d, b.inputs['Base Color']); r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = rough; L.new(img('rough', True), r.inputs['Value']); L.new(r.outputs['Result'], b.inputs['Roughness'])
    if os.path.exists(T(tex + '_nor.jpg')): n = N.new('ShaderNodeBump'); n.inputs['Strength'].default_value = .25 * bump; n.inputs['Distance'].default_value = .001; L.new(img('rough', True), n.inputs['Height']); L.new(n.outputs['Normal'], b.inputs['Normal'])
    return m
def knit(name, color):
    m, N, L, b = mat(name, color, .92, sheen=.35); c = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 520; L.new(c.outputs['Object'], v.inputs['Vector']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .55; u.inputs['Distance'].default_value = .0007; u.invert = True; L.new(v.outputs['Distance'], u.inputs['Height']); L.new(u.outputs['Normal'], b.inputs['Normal'])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = .8; r.inputs['To Min'].default_value = 1.25; r.inputs['To Max'].default_value = .6; L.new(v.outputs['Distance'], r.inputs['Value']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = lin(color); L.new(r.outputs['Result'], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color']); return m
RM = {}
def robot_mat(col, kind):
    if (col, kind) in RM: return RM[col, kind]
    c = lin(col); l = sum(c[:3]) / 3
    if kind == 'fabric': m = knit('knit' + col, col if col != '#bc7a40' else '#a8662f')
    elif col in ('#0b0d10', '#0e1013'): m = mat('glass', '#050608', .05, 0, 1.)[0]
    elif col in ('#bc7a40', '#b5672f'): m = mat('copper' + col, '#c98952', .27, 1.)[0]
    elif col in ('#8c9196', '#5e6368'): m, N, L, b = mat('metal' + col, col, .32, .95); noise_rough(N, L, b, 90, .24, .42)
    elif l > .5: m, N, L, b = mat('shell' + col, '#e9e5dd', .36, 0, .22, coat_rough=.22); noise_rough(N, L, b, 55, .32, .44, .10)
    else: m, N, L, b = mat('dark' + col, '#24272a', .46, 0, .1); noise_rough(N, L, b, 70, .40, .55, .12)
    RM[col, kind] = m; return m

# ---------- robot meshes, one per link
CM = json.load(open(HERE + '/cup_motion.json')) if os.path.exists(HERE + '/cup_motion.json') else None; Z = np.load(HERE + ('/robot_hand.npz' if CM else '/robot_full.npz')); keys = json.loads(str(Z['keys'])); by = {}
for i, (l, c, k) in enumerate(keys): by.setdefault(l, []).append((i, c, k))
def mesh(name, V, F): m = bpy.data.meshes.new(name); m.from_pydata(V.tolist() if hasattr(V, 'tolist') else V, [], F.tolist() if hasattr(F, 'tolist') else F); m.update(); return m
RL = {}
for l, G in by.items():
    V, F, I, o = [], [], [], 0; me = None
    for s, (i, c, k) in enumerate(G): V.append(Z[f'v{i}']); F.append(Z[f't{i}'] + o); I += [s] * len(Z[f't{i}']); o += len(Z[f'v{i}'])
    me = mesh('R_' + l, np.concatenate(V), np.concatenate(F)); [me.materials.append(robot_mat(c, k)) for _, c, k in G]; me.polygons.foreach_set('material_index', np.array(I, np.int32)); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(36)); RL[l] = me
S.render.fps = M['fps']; frames = np.arange(M['frames']); root = S.collection
SHOT = dict(open=(0, 119), wall=(60, 179), row=(120, 239), close=(120, 239), hands=(120, 254), low=(120, 262), grab=(120, 214), walk=(30, 149))[a.shot.split('_')[0]]; f0, f1 = SHOT
DARK = {2, 13, 24, 34, 46}; DL = {}; CUPOB = {}; CM_START = {}
if a.cup is not None: CM_START[a.cup] = a.start
def dark(l):                                                                       # the same robot in a charcoal suit
    if l not in DL:
        DL[l] = RL[l].copy(); DL[l].materials.clear()
        for m in RL[l].materials: DL[l].materials.append(SUIT.get(m.name.split('#')[0].split('.')[0], m))
    return DL[l]
sm_, N_, L_, b_ = mat('suit', '#33373b', .42, 0, .15); noise_rough(N_, L_, b_, 60, .38, .5, .1); SUIT = dict(shell=sm_)
def animate(ob, tr):
    q = tr[:, 3:7].copy(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; ob.rotation_mode = 'QUATERNION'; ac = bpy.data.actions.new('a'); ob.animation_data_create().action = ac
    for path, dat in (('location', tr[:, :3]), ('rotation_quaternion', q)):
        for k in range(dat.shape[1]): fc = ac.fcurves.new(path, index=k); fc.keyframe_points.add(len(frames)); fc.keyframe_points.foreach_set('co', np.stack([frames, dat[:, k]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(len(frames), np.int32)); fc.update()
    if hasattr(ob.animation_data, 'action_slot') and ob.animation_data.action_slot is None: ob.animation_data.action_slot = ac.slots[0]
crew = bpy.data.collections.new('cell'); KEEP = {s['i'] for s in M['stations']}; idle_shot = a.shot == 'open'
CUPAT = {}; PLAT = {}; RECS = []
if CM:
    cm = np.fromfile(HERE + '/cup_motion.bin', np.float32).reshape(CM['robots'], CM['frames'], len(CM['links']), 7); rg = random.Random(7); order = [i for i in range(50) if i not in (25, 26, 27, 28, 29)]; rg.shuffle(order); first = [a.cup] if a.cup is not None else [22, 21, 12, 17]
    PM = json.load(open(HERE + '/plate_motion.json')); pmo = np.fromfile(HERE + '/plate_motion.bin', np.float32).reshape(PM['robots'], PM['frames'], len(PM['links']), 7)
    # cup and plate kitchens alternate; the film's close shots: 22 and 21 take a cup, 27 and 32 a plate
    order = first + [i for i in order if i not in first]; want = {22: 'c', 21: 'c', 12: 'c', 17: 'p', 32: 'p', 33: 'p'}; kinds = [want.get(i) or ('p' if (i // 5 + i) % 2 else 'c') for i in order]; nc = np_ = 0
    for i, k_ in zip(order, kinds):
        if k_ == 'p' and np_ < PM['robots']: PLAT[i] = (np_, CM_START.get(i, rg.randint(40, 200))); np_ += 1
        elif nc < CM['robots']: CUPAT[i] = (nc, CM_START.get(i, rg.randint(40, 150))); nc += 1
    if a.shot == 'walk': CUPAT = {i: v for i, v in CUPAT.items() if i > 4}; PLAT = {i: v for i, v in PLAT.items() if i > 4}
    RECS = [(n, *v, cm, CM) for n, v in CUPAT.items()] + [(n, *v, pmo, PM) for n, v in PLAT.items()]
    HAND_ = [l for l in RL if l.startswith('rh_')]
def animate_cup(ob, tr, start):                                                     # a recording that starts elsewhere in time
    global frames; k = np.clip(np.arange(f0 - 2, f1 + 3) - f0 + start, 0, len(tr) - 1); old = frames; frames = np.arange(f0 - 2, f1 + 3); animate(ob, tr[k]); frames = old
R0 = mo[[M['robots'].index('idle_0')]][0, 0]
def still_hand(l, col, parent, dark_):                                            # fingers of a robot whose recording has none: at rest, fixed to the hand
    for h_ in HAND_:
        o = bpy.data.objects.new('f', dark(h_) if dark_ else RL[h_]); col.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = REST_[h_]
REST_ = {k: Matrix(v) for k, v in CM['rest'].items()} if CM else {}
for r, name in enumerate(M['robots']):
    kind, num = name.split('_'); num = int(num)
    if kind == 'idle' or (kind == 'walk') != (a.shot == 'walk') and kind == 'walk' or idle_shot: continue
    if a.shot == 'walk' and kind == 'work' and num < 5: continue                                   # their benches are free: these robots are the ones that walk
    if kind == 'work' and (num in CUPAT or num in PLAT) and not idle_shot: continue
    for b, l in enumerate(M['bodies']):
        if l in RL: ob = bpy.data.objects.new(f'{name}_{l}', dark(l) if kind == 'work' and num in DARK else RL[l]); (crew if kind == 'work' else root).objects.link(ob); animate(ob, mo[r, :, b]); CM and l == 'right_wrist_side' and still_hand(l, crew if kind == 'work' else root, ob, kind == 'work' and num in DARK)
for num, n_, st_, cm, CM_ in ([] if idle_shot else RECS):                        # robots that do the cup job: both trained controllers, fingers and cup from the physics
    s = M['stations'][num]; e = bpy.data.objects.new('cs', None); crew.objects.link(e); e.location = (s['x'], s['y'], 0)
    for b, l in enumerate(CM_['links']):
        key = l if l in RL else 'rh_' + l
        if key in RL and l != 'cup': ob = bpy.data.objects.new(f'c{num}_{l}', dark(key) if num in DARK else RL[key]); crew.objects.link(ob); ob.parent = e; animate_cup(ob, cm[n_, :, b], st_)
        if l == 'cup': CUPOB[num] = ob = bpy.data.objects.new(f'c{num}_cup', None); crew.objects.link(ob); ob.parent = e; animate_cup(ob, cm[n_, :, b], st_)
if idle_shot:                                                                     # everyone stands beside the bench, facing down the lane
    for s in M['stations']:
        r = M['robots'].index(f"idle_{(s['i'] * 5 + s['i'] // 5) % 6}"); e = bpy.data.objects.new('stand', None); crew.objects.link(e); p0 = mo[r, 0, 0]; e.location = (s['x'] - .62 - p0[0] + random.uniform(-.05, .05), s['y'] + .15 - p0[1] + random.uniform(-.1, .1), 0)
        for b, l in enumerate(M['bodies']):
            if l in RL: ob = bpy.data.objects.new(f"i{s['i']}_{l}", dark(l) if s['i'] in DARK else RL[l]); crew.objects.link(ob); animate(ob, mo[r, :, b]); ob.parent = e; CM and l == 'right_wrist_side' and still_hand(l, crew, ob, s['i'] in DARK)

# ---------- kitchens
def boxes(L):
    bm = bmesh.new()
    for z, p, q in L:
        big = max(z) > .06; t = bmesh.ops.create_cube(bm, size=1.); vs = t['verts']; bmesh.ops.scale(bm, vec=[2 * v for v in z], verts=vs); e = list({e for v in vs for e in v.link_edges})
        if big and min(z) > .004: g = bmesh.ops.bevel(bm, geom=e, offset=min(.0025, min(z) * .5), segments=2, affect='EDGES', profile=.6); vs = list({v for f in g['faces'] for v in f.verts} | {v for v in vs if v.is_valid})
        bmesh.ops.transform(bm, matrix=Matrix.LocRotScale(Vector(p), Quaternion(q), None), verts=vs)
    m = bpy.data.meshes.new('b'); bm.to_mesh(m); bm.free(); return m
def rods(L):
    V, F, o = [], [], 0
    for r, h, p, q in L:
        n = 40 if r > .015 else 16 if r > .005 else 8; R = np.array(Quaternion(q).to_matrix()); t = np.arange(n) * 2 * math.pi / n; ring = np.stack([r * np.cos(t), r * np.sin(t), 0 * t], 1)
        P = np.concatenate([ring - [0, 0, h], ring + [0, 0, h]]) @ R.T + p; V.append(P); F += [[o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i] for i in range(n)] + [[o + n + i for i in range(n)], [o + i for i in reversed(range(n))]]; o += 2 * n
    m = mesh('r', np.concatenate(V), F); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(40)); return m
DP = dict(plate=[(0, 0), (.064, 0), (.067, .001), (.071, .005), (.100, .0115), (.116, .0185), (.1195, .0205), (.120, .022), (.1185, .0232), (.115, .0222), (.098, .0155), (.076, .0095), (.066, .0078), (0, .0072)], cup=[(0, .002), (.027, .002), (.029, 0), (.032, 0), (.0345, .004), (.0365, .012), (.0395, .06), (.0402, .093), (.0396, .0952), (.0380, .0952), (.0372, .093), (.0362, .06), (.0335, .014), (.028, .008), (0, .0072)], bowl=[(0, .002), (.03, .002), (.032, 0), (.036, 0), (.0385, .005), (.052, .017), (.066, .037), (.0745, .057), (.0748, .0592), (.0735, .0602), (.072, .059), (.063, .039), (.049, .020), (.034, .0095), (0, .0075)])
def lathe(kind, p, q):
    pr = DP[kind]; n = 72; R = np.array(Quaternion(q).to_matrix()); t = np.arange(n) * 2 * math.pi / n; V = np.concatenate([np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], 1) for r, z in pr]) @ R.T + p; F = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(pr) - 1) for i in range(n)]
    if kind == 'cup':                                                                                     # handle
        m = 14; u = np.linspace(-1.25, 1.25, m); c = np.stack([.0385 + .024 * np.cos(u), 0 * u, .05 + .028 * np.sin(u)], 1); o = len(V); W = []
        for i in range(m): d = np.array([-.024 * math.sin(u[i]), 0, .028 * math.cos(u[i])]); d /= np.linalg.norm(d); e = np.cross(d, [0, 1, 0]); W += [c[i] + .0042 * (math.cos(k) * e) + .006 * np.array([0, math.sin(k), 0]) for k in np.arange(10) * math.pi / 5]
        V = np.concatenate([V, np.array(W) @ R.T + p]); F += [[o + i * 10 + k, o + i * 10 + (k + 1) % 10, o + (i + 1) * 10 + (k + 1) % 10, o + (i + 1) * 10 + k] for i in range(m - 1) for k in range(10)]
    return V, F
def dishes(L):
    V, F, o = [], [], 0
    for k, p, q in L: v, f = lathe(k, np.array(p), q); V.append(v); F += [[i + o for i in g] for g in f]; o += len(v)
    m = mesh('d', np.concatenate(V), F); m.shade_smooth(); return m
DP['tumbler'] = DP['cup']; ST['plate'] = dict(shapes=ST['lower']['shapes'], dishes=[d for d in ST['lower']['dishes'] if not (d[0] == 'bowl' and d[1][0] < .1) and not (d[0] == 'plate' and d[1][2] < .5) and not (d[0] == 'cup' and d[1][1] > -.3)]); ST['cup'] = dict(shapes=ST['upper']['shapes'], dishes=[d for d in ST['upper']['dishes'] if d[0] != 'cup' and not (d[1][2] > .85 and -.42 < d[1][1] < .22)])
KM = {}
for st, D in ST.items():
    g = {}
    for t, mt, z, p, q in D['shapes']: g.setdefault((mt, 'b' if t == 6 else 'r'), []).append((z, p, q) if t == 6 else (z[0], z[1], p, q))
    KM[st] = [(k[0], boxes(v) if k[1] == 'b' else rods(v)) for k, v in g.items()] + [(k, dishes([d for d in D['dishes'] if d[0] == k])) for k in ('plate', 'cup', 'bowl') if any(d[0] == k for d in D['dishes'])]
    for _, m in KM[st]: m.materials.append(None); m.shade_smooth() if False else None
steel = mat('steel', '#d6d8d9', .30, 1., aniso=.4)[0]
FIX = dict(steel=steel, rack=mat('rack', '#c9ccce', .3, .85)[0], dark=mat('dark', '#17181a', .5)[0], plate=mat('ceramic', '#f1eee6', .12, 0, .6, sss=.05)[0], glaze=mat('glaze', '#e9e5dc', .14, 0, .6)[0])
CUPS = [mat('cup' + c, c, .2, 0, .5)[0] for c in ('#eceae6', '#eceae6', '#d9d6cf', '#3c4043')]; BOWL = [mat('bowl' + c, c, .25, 0, .4)[0] for c in ('#e9e7e2', '#b5452f', '#5b6165', '#e9e7e2')]
PANEL = [mat('white', '#f1f1ef', .36)[0]]; TOP = [pbr('oak', 'oak_veneer_01', 1.5, rough=(.3, .6), sat=.45, val=1.9, tint='#fdf8ef')]
STEEL_DOOR = steel
for i, s in enumerate(M['stations']):
    if i not in KEEP: continue
    p = random.randrange(len(PANEL)); top = random.choice(TOP); door = STEEL_DOOR if random.random() < .5 else PANEL[p]; cup = random.choice(CUPS); bowl = random.choice(BOWL); mx = Matrix.Translation((s['x'], s['y'], 0)) @ Matrix.Rotation(s['yaw'], 4, 'Z')
    for k, m in KM['closed' if idle_shot or (a.shot == 'walk' and i < 5) else 'cup' if i in CUPAT else 'plate' if i in PLAT else s['state']]:
        ob = bpy.data.objects.new(f"K{i}_{k}", m); crew.objects.link(ob); ob.matrix_world = mx; ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = FIX.get(k) or dict(panel=PANEL[p], door=door, wood=top, cup=cup, bowl=bowl).get(k) or FIX['steel']

TUM = dishes([('tumbler', (0, 0, 0), (1, 0, 0, 0))]); TUM.materials.append(CUPS[0])
PLT = dishes([('plate', (0, 0, 0), (1, 0, 0, 0))]); PLT.materials.append(FIX['plate']); PLCOL = [FIX['plate'], FIX['plate'], mat('plateblue', '#5d7f92', .15, 0, .6)[0], mat('platesand', '#d8c3a0', .15, 0, .6)[0]]
Q90 = (math.sqrt(.5), 0, 0, 0)                                                      # draining stand: base, two ridges, four posts, as in the physics
STM = [boxes([((.075, .05, .006), (0, 0, .006), I_)]) for I_ in [(1, 0, 0, 0)]][0]; STM.materials.append(FIX['steel']); QX = (math.sqrt(.5), math.sqrt(.5), 0, 0)
STR = rods([(.003, .033, (q, 0, .0219), QX) for q in (-.055, .055)] + [(.003, .032, (q, b, .041), (1, 0, 0, 0)) for q in (-.045, .045) for b in (-.021, .021)]); STR.materials.append(FIX['steel'])
for num, (n_, st_) in PLAT.items():
    s = M['stations'][num]; p = PM['cups'][n_][:2]
    for m in (STM, STR): ob = bpy.data.objects.new('stand', m); crew.objects.link(ob); ob.location = (s['x'] + p[0], s['y'] + p[1] - .0311, .9)
for num, e in CUPOB.items():
    if num in PLAT: ob = bpy.data.objects.new('plt', PLT); crew.objects.link(ob); ob.parent = e; ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = PLCOL[2] if num == a.cup else random.choice(PLCOL); continue
    ob = bpy.data.objects.new('tum', TUM); crew.objects.link(ob); ob.parent = e; ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = mat('cupred', '#c2492c', .2, 0, .5)[0] if num == a.cup else random.choice(CUPS)
# ---------- hall: rows of white benches facing one way, black cable screens along every row, light tubes from floor to ceiling
PX, PY, NX, NY = M['hall']; CX, CY, TX, TY, HZ = NX * PX, NY * PY, 2, 4, 9.6; I = (1, 0, 0, 0)
ox = [(i - (TX - 1) / 2) * CX for i in range(TX)]; oy = [(j - (TY - 1) / 2) * CY for j in range(TY)]
if a.shot in ('close', 'hands', 'walk', 'row') : pass
for x in ox:
    for y in oy: e = bpy.data.objects.new('cell', None); e.instance_type = 'COLLECTION'; e.instance_collection = crew; e.location = (x, y, 0); root.objects.link(e)
X1, Y1 = TX * CX / 2 + 2.6, TY * CY / 2 + 2.2; X0, Y0 = -X1 - 1.2, -Y1
def quad(n, v, m): o = bpy.data.objects.new(n, mesh(n, v, [[0, 1, 2, 3]])); o.data.materials.append(m); root.objects.link(o); return o
def put(n, L_, m, rod=False): me = (rods if rod else boxes)(L_); me.materials.append(m); o = bpy.data.objects.new(n, me); root.objects.link(o); return o
fl, N, L, b = mat('floor', '#c9cac9', .3, 0, .2, coat_rough=.16); noise_rough(N, L, b, 1.1, .24, .46, 0, 8); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T('smooth_concrete_floor_diff.jpg')); t.projection = 'BOX'; c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.16,) * 3; L.new(c.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector']); h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .1; h.inputs['Value'].default_value = 2.6; L.new(t.outputs[0], h.inputs['Color']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .45; x.inputs[6].default_value = lin('#c6c8c8'); L.new(h.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
quad('floor', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], fl)
put('joints', [((.004, (Y1 - Y0) / 2, .0004), (x, 0, .0004), I) for x in np.arange(X0 + 5, X1, 5.2)] + [(((X1 - X0) / 2, .004, .0004), (0, y, .0004), I) for y in np.arange(Y0 + 4, Y1, 5.8)], mat('joint', '#8b8d8e', .8)[0])
wall = mat('wall', '#f7f8f8', .7)[0]; black = mat('blackwall', '#1d2023', .6)[0]; iron = mat('iron', '#17191b', .42)[0]; galv, N, L, b = mat('galv', '#a9adb0', .42, .8); noise_rough(N, L, b, 40, .34, .5); seam = mat('seam', '#c4c6c7', .8)[0]; whitesteel = mat('whitesteel', '#d9dbdc', .5)[0]
quad('w+y', [(X0, Y1, 0), (X1, Y1, 0), (X1, Y1, HZ), (X0, Y1, HZ)], wall); quad('w-y', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, HZ), (X0, Y0, HZ)], wall); quad('w+x', [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, HZ), (X1, Y0, HZ)], wall); quad('w-x', [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, HZ), (X0, Y0, HZ)], wall)
put('black', [((.04, (Y1 - Y0) * .36, 3.9), (X0 + .05, 0, 3.9), I)], black)
put('seams', [((.006, .004, HZ / 2), (x, sy * (Y1 - .004), HZ / 2), I) for x in np.arange(X0 + 3.6, X1, 3.6) for sy in (-1, 1)] + [((.004, .006, HZ / 2), (X1 - .004, y, HZ / 2), I) for y in np.arange(Y0 + 3.6, Y1, 3.6)], seam)
put('bseams', [((.004, .006, 3.9), (X0 + .092, y, 3.9), I) for y in np.arange(-Y1 * .7, Y1 * .71, 3.6)], iron)
# rows: screens on posts, docks in the gaps between benches, light tubes
rowx = [x + (i + .5 - NX / 2) * PX for x in ox for i in range(NX)]; gapy = [(j - TY * NY / 2) * PY for j in range(TY * NY + 1)]; LY = TY * CY / 2 + .5; sc = .63 + .16
put('screens', [((.012, LY, .085), (x + sc, 0, z), I) for x in rowx for z in (.42, .61)] + [((.05, LY, .008), (x + sc + .045, 0, .705), I) for x in rowx], iron)
put('posts', [((.02, .02, .40), (x + sc + .034, y + d, .40), I) for x in rowx for y in gapy[:-1] for d in (.45, PY - .45)] + [((.06, .05, .004), (x + sc + .04, y + d, .004), I) for x in rowx for y in gapy[:-1] for d in (.45, PY - .45)], galv)
dock = [((.36, .23, .018), (-.02, 0, .018), I), ((.30, .19, .016), (-.02, 0, .05), I), ((.045, .035, .60), (.26, 0, .64), I), ((.035, .06, .05), (.24, 0, 1.20), I), ((.11, .016, .016), (.10, .13, 1.235), I), ((.11, .016, .016), (.10, -.13, 1.235), I), ((.018, .145, .02), (.21, 0, 1.235), I), ((.012, .045, .16), (.285, 0, 1.36), I), ((.03, .012, .13), (.20, 0, 1.02), I)]
dk = boxes(dock); dk.materials.append(mat('dock', '#141618', .38, 0, .15)[0]); lamp = boxes([((.004, .10, .004), (-.33, 0, .068), I)]); gm = bpy.data.materials.new('green'); gm.use_nodes = True; gb = gm.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = (.05, .9, .45, 1); gb.inputs['Emission Strength'].default_value = 3; lamp.materials.append(gm)
cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.bevel_resolution = 2
for k in range(3):
    sp = cu.splines.new('NURBS'); rg = random.Random(k); P_ = [(.26, .03 * k, .5), (.33, .06 + .05 * k, .2), (.36, .1, .02)] + [(.40 + .14 * math.cos(t * 1.1 + k), .32 + .16 * math.sin(t * 1.1 + k) + .02 * t, .012 + .004 * k) for t in range(9)] + [(.5, .62 + .1 * k, .02), (.52, .75, .3)]; sp.points.add(len(P_) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for q_, p_ in zip(sp.points, P_): q_.co = (*p_, 1)
cu.materials.append(mat('cable', '#111213', .5)[0])
font = bpy.data.fonts.load(glob.glob(HERE + '/blender/*/datafiles/fonts/Inter.woff2')[0])
def text(t, loc, rot, size, m, al='CENTER', sp=1., ext=0.): c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = font; c.size = size; c.align_x = al; c.align_y = 'CENTER'; c.space_character = sp; c.extrude = ext; c.materials.append(m); o = bpy.data.objects.new('t', c); o.location = loc; o.rotation_euler = rot; root.objects.link(o); return o
ink = mat('ink', '#4c5054', .6)[0]; R90 = math.pi / 2
for i, x in enumerate(rowx):
    for j, y in enumerate(gapy[:-1]):
        for m in (dk, lamp, cu): o = bpy.data.objects.new('dock', m); o.location = (x + .28, y, 0); root.objects.link(o)
        text(f"{'ABCDEFGHIJKLMNPQRSTU'[i]}{j + 1:02d}", (x - .22, y, .002), (0, 0, -R90), .19, ink)
em = bpy.data.materials.new('tube'); em.use_nodes = True; eb = em.node_tree.nodes['Principled BSDF']; eb.inputs['Base Color'].default_value = (1, 1, 1, 1); eb.inputs['Emission Color'].default_value = (.93, .97, 1., 1); eb.inputs['Emission Strength'].default_value = 11.
tubes = [(x + sc + .10, y) for i, x in enumerate(rowx) for j, y in enumerate(gapy) if (j + (i // 2) % 2) % 2 == 0 and i % 2 == 0 and abs(y) > 1.2 * PY and not (a.shot[:4] in ('clos', 'hand', 'walk') and math.hypot(x - ox[0], y - oy[1]) < 0)]; put('tubes', [(.024, 4.5, (x, y, 4.80), I) for x, y in tubes], em, True)
put('tubeback', [((.028, .028, .03), (x, y, z), I) for x, y in tubes for z in (.29, 3.3, 6.3, 9.3)] + [((.008, .008, .14), (x, y, .14), I) for x, y in tubes] + [((.07, .07, .006), (x, y, .006), I) for x, y in tubes], galv); put('tubewire', [(.003, .25, (x, y, HZ - .25), I) for x, y in tubes], iron, True)
colx = [rowx[k] + sc + .12 for k in (2, 8, 14)] ; coly = [gapy[k] for k in (2, 7, 13, 18)]; H = [((.13, .012, HZ / 2), (0, .13, HZ / 2), I), ((.13, .012, HZ / 2), (0, -.13, HZ / 2), I), ((.012, .13, HZ / 2), (0, 0, HZ / 2), I)]; put('columns', [(z, (p[0] + x, p[1] + y, p[2]), q) for x in colx for y in coly for z, p, q in H], iron)
# racks beside three of the columns
rk = [((.30, .015, 1.05), (0, .285, 1.08), I), ((.30, .015, 1.05), (0, -.285, 1.08), I), ((.30, .30, .015), (0, 0, 2.12), I), ((.30, .30, .03), (0, 0, .05), I), ((.012, .27, 1.02), (.27, 0, 1.08), I)] + [((.25, .235, .036), (.0, 0, .30 + .098 * k), I) for k in range(18) if k not in (3, 4, 11)]
rkm = boxes(rk); rkm.materials.append(iron); led = boxes([((.003, .004, .004), (-.252, -.2 + .03 * k, .30 + .098 * u), I) for u in range(18) if u not in (3, 4, 11) for k in range(3 + u % 4)]); lm = bpy.data.materials.new('led'); lm.use_nodes = True; q_ = lm.node_tree.nodes['Principled BSDF']; q_.inputs['Emission Color'].default_value = (.4, .75, 1, 1); q_.inputs['Emission Strength'].default_value = 5; led.materials.append(lm)
for x, y in ((colx[1], coly[1]), (colx[2], coly[2]), (colx[0], coly[2]), (colx[1], coly[3])):
    for m in (rkm, led): o = bpy.data.objects.new('rack', m); o.location = (x - .1, y - .55, 0); o.rotation_euler = (0, 0, R90); root.objects.link(o)
# roof: white deck on open web joists, dark girders, pipes and trays, light strips
deck = mat('deck', '#e9ebec', .55, .2)[0]; quad('deck', [(X0, Y0, HZ + .42), (X0, Y1, HZ + .42), (X1, Y1, HZ + .42), (X1, Y0, HZ + .42)], deck)
chord, web = [], []; ang = math.radians(48)
for x in np.arange(X0 + .8, X1, 1.6):
    chord += [((.03, (Y1 - Y0) / 2, .02), (x, 0, HZ + z), I) for z in (-.32, .34)]; n = int((Y1 - Y0) / .66)
    for k in range(n): s_ = 1 if k % 2 else -1; web.append((.010, .33 / math.cos(ang - .55), (x, Y0 + .33 + .66 * k, HZ + .01), tuple(Quaternion((1, 0, 0), s_ * .785))))
put('chords', chord, whitesteel); put('webs', web, whitesteel, True); put('girders', [((.10, (Y1 - Y0) / 2, .22), (x, 0, HZ - .16), I) for x in colx] + [(((X1 - X0) / 2, .08, .16), (0, y, HZ - .10), I) for y in coly], iron)
put('pipes', [(.05, (X1 - X0) / 2, (0, y, HZ - .5), tuple(Quaternion((0, 1, 0), R90))) for y in np.arange(Y0 + 4, Y1, 8.7)] + [(.03, (Y1 - Y0) / 2, (x, 0, HZ - .44), tuple(Quaternion((1, 0, 0), R90))) for x in np.arange(X0 + 3, X1, 10.4)], galv, True)
sk = bpy.data.materials.new('sky'); sk.use_nodes = True; q_ = sk.node_tree.nodes['Principled BSDF']; q_.inputs['Emission Color'].default_value = (.95, .98, 1., 1); q_.inputs['Emission Strength'].default_value = 2.6
put('skylights', [((.6, 1.2, .01), (x, y, HZ + .40), I) for x in np.arange(X0 + 4, X1, 5.2) for y in np.arange(Y0 + 4, Y1, 5.8)], sk)
# lettering: says plainly what this is
text('SIMULATION', (0, Y1 - .03, 6.6), (R90, 0, 0), 2.1, mat('sign', '#3a3e42', .5)[0], sp=1.35, ext=.02); wh = mat('signw', '#e4e6e7', .5)[0]; text('IN SIMULATION', (X0 + .12, 0, 5.2), (R90, 0, R90), 1.9, wh, sp=1.1, ext=.01); text('Reinforcement Learning', (X0 + .12, -7.6, 3.75), (R90, 0, R90), .5, wh, al='LEFT', ext=.01)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.9, .95, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .35

# ---------- shots
ri = {n: i for i, n in enumerate(M['robots'])}; pos = lambda n, f, b='pelvis': mo[ri[n], f, M['bodies'].index(b), :3]
C = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', C); root.objects.link(cam); S.camera = cam; cam.rotation_mode = 'QUATERNION'; C.sensor_width = 36
def aim(f, eye, at, lens, focus=None, fst=4.):
    eye, at = Vector(eye), Vector(at); q = (at - eye).to_track_quat('-Z', 'Y'); 
    if f > f0 and cam.rotation_quaternion.dot(q) < 0: q.negate()
    cam.location = eye; cam.rotation_quaternion = q; C.lens = lens; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f); C.keyframe_insert('lens', frame=f); C.dof.use_dof = True; C.dof.aperture_fstop = fst; C.dof.focus_distance = (Vector(focus) - eye).length if focus is not None else (at - eye).length; C.dof.keyframe_insert('focus_distance', frame=f)
sm = lambda u: u * u * (3 - 2 * u)
L0 = Vector((ox[0], oy[1], 0)); L1 = Vector((ox[1], oy[1], 0))
for f in range(f0 - 1, f1 + 2):
    u = (f - f0) / (f1 - f0); k = np.clip(np.arange(f - 9, f + 10), 0, M['frames'] - 1); e = u
    if a.shot == 'open': aim(f, (3.6, -Y1 + 4.6 + 2.2 * e, 4.3 - .15 * e), (2.4, 4., .55), 29, (3.4, -Y1 + 13, 1), 11)
    if a.shot == 'wall': aim(f, (X1 - .6 - 1.8 * e, PY * .5, 5.0), (X0, PY * .5 - .5, 3.0), 27, (X1 - 12, 0, 1), 11)
    if a.shot == 'row': aim(f, (ox[0] - 10.6 + .9 * e, 1.05, 1.95), (X1, .75, 2.2), 32, (ox[0] - 8.0, 1.4, 1.2), 5.6)
    if a.shot == 'walk': p = mo[ri['walk_3'], k, 0, :3].mean(0); aim(f, (.62 - .1 * e, p[1] + 5.2 - .7 * e, .95), (.30, p[1] - .4, .93), 36, p + [0, .1, .4], 3.2)
    if a.shot.split('_')[0] in ('close', 'hands', 'grab', 'low'):
        n = a.shot.split('_')[1]; s = M['stations'][int(n)]; O = np.array([ox[0] + s['x'], oy[1] + s['y'], 0]); hd = O + [-.4, .1, 1.]
        if a.shot[0] == 'c': aim(f, O + [1.75 - .15 * e, -1.25 + .45 * e, 1.42], O + [-.3, .12, 1.12], 38, hd + [0, 0, .3], 3.)
        elif a.shot[0] == 'l': v = sm(min(1., e * 1.25)); aim(f, O + [-.98 + .10 * e, -1.62 + .12 * e, 1.18 - .14 * v], O + [-.12, -.16, .90 - .42 * v], 34, O + [-.12, -.28, .85 - .45 * v], 3.4)
        elif a.shot[0] == 'g': aim(f, O + [1.22 - .12 * e, .02 - .10 * e, 1.46 - .03 * e], O + [-.16, -.03, 1.11], 33, O + [.08, -.1, .97], 2.8)
        else: aim(f, O + [-.62 - .12 * e, -1.75 + .15 * e, 1.34 - .08 * e], O + [-.10, -.14, .88 - .20 * e], 36, O + [.0, -.2, .9 - .2 * e], 3.2)
# ---------- render
S.use_nodes = True; ct = S.node_tree; ct.nodes.clear(); rl = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare'); co = ct.nodes.new('CompositorNodeComposite')
try: gl.glare_type = 'BLOOM'
except Exception: gl.glare_type = 'FOG_GLOW'
for k, v in (('Threshold', 3.), ('Strength', .10), ('Size', .3)):
    if k in gl.inputs: gl.inputs[k].default_value = v
ct.links.new(rl.outputs['Image'], gl.inputs['Image']); hs = ct.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = .55; ct.links.new(gl.outputs['Image'], hs.inputs['Image']); ct.links.new(hs.outputs['Image'], co.inputs['Image'])
R = S.render; R.engine = 'CYCLES'; cy = S.cycles; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices()
for d in P.devices: d.use = d.type == 'OPTIX'
cy.device = 'GPU'; cy.samples = a.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_use_gpu = True; cy.max_bounces = 7; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_light_tree = True
R.use_persistent_data = True; R.use_motion_blur = not a.stills; R.motion_blur_shutter = .45; R.resolution_x, R.resolution_y, R.resolution_percentage = 1920, 1080, a.res; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Very High Contrast'; S.view_settings.exposure = EXPO
R.image_settings.file_format = 'JPEG' if a.stills else 'PNG'; R.image_settings.quality = 92; fr = range(f0, f1 + 1, 1) if not a.frames else range(a.frames[0], a.frames[1] + 1, a.frames[2])
print('objects', len(bpy.data.objects)); os.makedirs(a.out, exist_ok=True)
for f in fr:
    o = f'{a.out}/{a.shot}_{f:04d}' + ('.jpg' if a.stills else '.png')
    if os.path.exists(o): continue
    S.frame_set(f); R.filepath = o; bpy.ops.render.render(write_still=True)
