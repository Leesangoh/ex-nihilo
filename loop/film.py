"""blender -b -P film_v4.py -- SHOT(A..G) OUT [--frames a b step] [--res 50] [--spp 64]: the shots of The Loop, camera and hall measured from the film"""
import bpy, bmesh, glob, json, math, sys, os, argparse, random
import numpy as np
from mathutils import Matrix, Quaternion, Vector
A = argparse.ArgumentParser(); A.add_argument('shot'); A.add_argument('out'); A.add_argument('--frames', type=int, nargs=3); A.add_argument('--res', type=int, default=100); A.add_argument('--spp', type=int, default=96); A.add_argument('--stills', action='store_true'); A.add_argument('--cup', type=int); A.add_argument('--cpu', type=int, default=0); A.add_argument('--motion'); A.add_argument('--light', action='store_true'); A.add_argument('--sky', type=float, default=2.6); A.add_argument('--step', type=int, default=1); A.add_argument('--bounce', type=int, default=7); A.add_argument('--start', type=int, default=100); A.add_argument('--expo', type=float, default=1.0)
a = A.parse_args(sys.argv[sys.argv.index('--') + 1:]); HERE = os.path.dirname(os.path.abspath(__file__)); T = lambda f: os.path.join(HERE, 'tex', f)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M = json.load(open(HERE + '/motion.json')); NB = len(M['bodies']); mo = np.fromfile(HERE + '/motion.bin', np.float32).reshape(len(M['robots']), M['frames'], NB, 7); ST = json.load(open(HERE + '/station.json')); random.seed(4); EXPO = a.expo + dict(A=.3, B=.65, C=.1, D=.1, E=.25, F=.1, G=.1)[a.shot]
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
def pbr(name, tex, size, tint=None, bump=1., rough=(0., 1.), sat=1., val=1., coat=0., flat=None):
    m, N, L, b = mat(name, coat=coat); c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; oi = N.new('ShaderNodeObjectInfo'); L.new(c.outputs['Object'], mp.inputs['Vector']); L.new(oi.outputs['Random'], mp.inputs['Location'])
    def img(s, data): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T(f'{tex}_{s}.jpg'), check_existing=True); t.projection = 'BOX'; t.projection_blend = .15; t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L.new(mp.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
    d = img('diff', False); h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(d, h.inputs['Color']); d = h.outputs['Color']
    if flat: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = flat[0]; L.new(d, x.inputs[6]); x.inputs[7].default_value = lin(flat[1]); d = x.outputs[2]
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
    elif l > .5: m, N, L, b = mat('shell' + col, '#cfcecb', .5, 0, .08, coat_rough=.3); noise_rough(N, L, b, 55, .32, .44, .10)
    else: m, N, L, b = mat('dark' + col, '#24272a', .46, 0, .1); noise_rough(N, L, b, 70, .40, .55, .12)
    RM[col, kind] = m; return m

# ---------- robot meshes, one per link
CM = json.load(open(HERE + '/cup_motion.json')) if os.path.exists(HERE + '/cup_motion.json') else None; Z = np.load(HERE + ('/robot_hand.npz' if CM else '/robot_full.npz')); keys = json.loads(str(Z['keys'])); by = {}
for i, (l, c, k) in enumerate(keys): by.setdefault(l, []).append((i, c, k))
def mesh(name, V, F): m = bpy.data.meshes.new(name); m.from_pydata(V.tolist() if hasattr(V, 'tolist') else V, [], F.tolist() if hasattr(F, 'tolist') else F); m.update(); return m
def link_mat(l, c, k):
    p_ = l.split('_', 1)[-1]; dk = robot_mat('#24272a', 'x'); wh = robot_mat('#f0ece5', 'x')
    if p_ in ('shoulder_yaw', 'elbow', 'wrist_yaw', 'hip_yaw', 'knee'): return dk
    if p_ == 'elbow': return dk if c == '#f3efe8' else wh
    if p_ == 'wrist_yaw': return wh
    if p_ == 'shoulder_yaw': return dk if (k == 'fabric' or c in ('#8c9196', '#5e6368')) else wh
    if p_ in ('shoulder_roll', 'shoulder_pitch', 'pitch', 'hip_yaw') and l != 'waist_yaw': return wh
    m = robot_mat(c, k)
    if m.name.startswith('shell'):
        if l == 'neck_yaw': return robot_mat('#0b0d10', 'x')
        if l.startswith('rh_') or 'wrist' in l: return robot_mat('#24272a', 'x')
    return m
GZ = np.load(HERE + '/garment.npz'); GM = json.loads(str(GZ['meta'])); GR = json.loads(str(GZ['rest'])); COVER = {}
def under(l, c, k, V, T):                                                          # what still shows below the covers: joints, collar, cuffs
    p_ = l.split('_', 1)[-1]; z = V[T][:, :, 2].mean(1)
    if l == 'waist_pitch' or p_ in ('shoulder_pitch', 'shoulder_roll'): return T[:0]
    if p_ == 'shoulder_yaw': return T[z < -.085]
    if p_ == 'elbow': return T if c == '#f3efe8' else T[z > -.05]
    if p_ == 'wrist_yaw': return T[z < -.075]
    if p_ == 'hip_yaw': return T[z < -.27]
    if p_ == 'knee': return T[(z > -.055) | (z < -.355)]
    return T
RL = {}
for l, G in by.items():
    V, F, I, o = [], [], [], 0; me = None
    for s, (i, c, k) in enumerate(G): T_ = under(l, c, k, Z[f'v{i}'], Z[f't{i}']); V.append(Z[f'v{i}']); F.append(T_ + o); I += [s] * len(T_); o += len(Z[f'v{i}'])
    me = mesh('R_' + l, np.concatenate(V), np.concatenate(F)); [me.materials.append(link_mat(l, c, k)) for _, c, k in G]; me.polygons.foreach_set('material_index', np.array(I, np.int32)); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(36)); RL[l] = me

def flipped(me, name):                                                             # the left hand is the right one mirrored
    m = me.copy(); m.name = 'R_' + name; co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co[1::3] *= -1; m.vertices.foreach_set('co', co); m.flip_normals(); m.update(); return m
RL['left_wrist_side'] = flipped(RL['right_wrist_side'], 'left_wrist_side')
for l in [x for x in RL if x.startswith('rh_')]: RL['lh_' + l[3:]] = flipped(RL[l], 'lh_' + l[3:])
K_ = 1.09                                                                          # the hall is drawn in the film's size; the robot is 1/1.09 of the film's, so it is drawn larger here instead of shrinking the hall

def cloth(name, color, ink=None, flip=False):
    m, N, L, b = mat(name, color, .86, sheen=.22); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rest'; w = N.new('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = 95; w.inputs['Distortion'].default_value = 0; L.new(at.outputs['Vector'], w.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 2; L.new(at.outputs['Vector'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .93; r.inputs['To Max'].default_value = 1.05; L.new(n.outputs[0], r.inputs['Value'])
    q = N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = .97; q.inputs['To Max'].default_value = 1.01; L.new(w.outputs['Fac'], q.inputs['Value']); y = N.new('ShaderNodeMath'); y.operation = 'MULTIPLY'; L.new(r.outputs[0], y.inputs[0]); L.new(q.outputs[0], y.inputs[1])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = lin(color); L.new(y.outputs[0], x.inputs[7]); col_ = x.outputs[2]
    if ink:                                                                        # the print, laid on by the place on the unmoved suit
        sx = N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'], sx.inputs[0]); co = N.new('ShaderNodeCombineXYZ'); uu = N.new('ShaderNodeMath'); uu.operation = 'MULTIPLY_ADD'; uu.inputs[1].default_value = (-1 if flip else 1) / .30; uu.inputs[2].default_value = .5; L.new(sx.outputs['Y'], uu.inputs[0]); vv = N.new('ShaderNodeMath'); vv.operation = 'MULTIPLY_ADD'; vv.inputs[1].default_value = 1 / .40; vv.inputs[2].default_value = -1.05 / .40; L.new(sx.outputs['Z'], vv.inputs[0]); L.new(uu.outputs[0], co.inputs[0]); L.new(vv.outputs[0], co.inputs[1])
        ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(HERE + '/suit_mark.png', check_existing=True); ti.image.colorspace_settings.name = 'Non-Color'; ti.extension = 'CLIP'; ti.interpolation = 'Cubic'; L.new(co.outputs[0], ti.inputs['Vector']); sc = N.new('ShaderNodeSeparateColor'); L.new(ti.outputs['Color'], sc.inputs[0]); fr = N.new('ShaderNodeMath'); fr.operation = 'GREATER_THAN'; fr.inputs[1].default_value = 0; L.new(sx.outputs['X'], fr.inputs[0]); pk = N.new('ShaderNodeMix'); L.new(fr.outputs[0], pk.inputs[0]); L.new(sc.outputs[1], pk.inputs[2]); L.new(sc.outputs[0], pk.inputs[3])
        for fac, c_, k_ in ((sc.outputs[2], ink[1], 1.), (pk.outputs[0], ink[0], .95)): mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = k_; L.new(fac, mm.inputs[0]); z = N.new('ShaderNodeMix'); z.data_type = 'RGBA'; L.new(mm.outputs[0], z.inputs[0]); L.new(col_, z.inputs[6]); z.inputs[7].default_value = lin(c_); col_ = z.outputs[2]
    L.new(col_, b.inputs['Base Color']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .12; u.inputs['Distance'].default_value = .0006; L.new(w.outputs['Fac'], u.inputs['Height']); L.new(u.outputs['Normal'], b.inputs['Normal']); return m
CLOTH = (cloth('cloth', '#c8c7c4'), cloth('clothdark', '#2f3336')); INK = (('#26292c', '#a3a4a4'), ('#b9bbbc', '#212427')); PRINT = {(d_, f_): cloth(f'print{d_}{f_}', ('#c8c7c4', '#2f3336')[d_], INK[d_], bool(f_)) for d_ in (0, 1) for f_ in (0, 1)}
def taller(V, F, W):                                                              # the collar runs on up into the head, so nothing shows between them from behind
    top = V[V[:, 2] > V[:, 2].max() - .0006]; c = (top[:, :2].min(0) + top[:, :2].max(0)) / 2; d = top[:, :2] - c; an, ra = np.arctan2(d[:, 1], d[:, 0]), np.hypot(*d.T); n = 48; A_ = np.arange(n) * 2 * np.pi / n - np.pi; R_ = np.array([max([r_ for a_, r_ in zip(an, ra) if abs((a_ - q + np.pi) % (2 * np.pi) - np.pi) < .2] or [.036]) for q in A_]); R_ = (np.roll(R_, 1) + R_ + np.roll(R_, -1)) / 3
    rows = [(-.008, .97), (.004, .985), (.018, .97), (.032, .96), (.046, .94), (.058, .90)]; z = V[:, 2].max(); X = np.concatenate([np.c_[c[0] + s * R_ * np.cos(A_), c[1] + s * R_ * np.sin(A_), np.full(n, z + h)] for h, s in rows]); q = np.array([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n] for j in range(len(rows) - 1) for i in range(n)] + [[j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n)]); w = np.zeros((len(X), W.shape[1]), W.dtype); w[:, 0] = 1
    return np.concatenate([V, X.astype(V.dtype)]), np.concatenate([F, (q + len(V)).astype(F.dtype)]), np.concatenate([W, w])
GZ = {k_: GZ[k_] for k_ in GZ.files}; GZ['v0'], GZ['f0'], GZ['w0'] = taller(GZ['v0'], GZ['f0'], GZ['w0'])
for i_, g_ in enumerate(GM):
    for dk_ in (0, 1):
        V_, F_ = GZ[f'v{i_}'], GZ[f'f{i_}']; me = mesh('G_' + g_['name'], V_, F_); me.materials.append(PRINT[dk_, 0] if g_['name'] == 'top' else CLOTH[dk_]); me.shade_smooth(); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', V_.ravel()); COVER[g_['name'], dk_] = (me, g_['links'], GZ[f'w{i_}'], g_.get('rest', {}))
ARM_ = {}; PEND = []
wc_ = cloth('waistcloth', '#c8c7c4'); me = RL['waist_yaw']; [me.materials.__setitem__(i_, wc_) for i_ in range(len(me.materials))]; co_ = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', co_.ravel()); s_ = 1.0 + .055 * np.clip((co_[:, 2] - .0) / .13, 0, 1) ** 1.3; co_[:, 0] *= s_; co_[:, 1] *= s_; me.vertices.foreach_set('co', co_.ravel()); me.update()      # the suit goes on over the waist
me = RL['waist_pitch']; [me.materials.__setitem__(i_, wc_) for i_ in range(len(me.materials))]; co_ = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co_); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', co_)      # and what shows of the trunk between the two pieces is cloth too
def bind():                                                                        # bones follow the links (poses exist only once the skeletons are in the scene)
    sc = bpy.context.scene.collection.objects
    for ao, _ in PEND: sc.link(ao)
    bpy.context.view_layer.update()
    for ao, ob in PEND:
        for l, t_ in ob.items(): c_ = ao.pose.bones[l].constraints.new('COPY_TRANSFORMS'); c_.target = t_; c_.target_space = 'LOCAL'; c_.owner_space = 'POSE'
    for ao, _ in PEND: sc.unlink(ao)
def arm_data(links, rest):
    k = tuple(links)
    if k not in ARM_:
        ad = bpy.data.armatures.new('sk'); ao = bpy.data.objects.new('sk', ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
        for l in k:
            p_, R_ = rest.get(l, (GR[l], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])); R_ = Matrix(R_); p_ = Vector(p_); e_ = ad.edit_bones.new(l); e_.head = p_; e_.tail = p_ + R_ @ Vector((0, .05, 0)); e_.align_roll(R_ @ Vector((0, 0, 1)))
        bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.scene.collection.objects.unlink(ao); ARM_[k] = ad
    return ARM_[k]
def dress(col, obs, parent=None, dk_=False):                                      # obs: link name -> its moving object
    if parent is None:                                                            # bones read places relative to a parent, so there has to be one
        parent = bpy.data.objects.new('m', None); col.objects.link(parent)
        for o_ in obs.values(): o_.parent = parent
    dk_ = int(bool(dk_))
    for (n_, d_), (me, links, W, rest_) in COVER.items():
        if d_ != dk_ or any(l not in obs for l in links): continue
        ao = bpy.data.objects.new('sk', arm_data(links, rest_)); col.objects.link(ao); ao.parent = parent; ao.hide_render = True
        PEND.append((ao, {l: obs[l] for l in links}))
        o = bpy.data.objects.new('cloth', me); col.objects.link(o); o.parent = parent
        if len(o.vertex_groups) == 0:
            for l in links: o.vertex_groups.new(name=l)
        if not me.get('weighted'):
            for j in range(len(links)):
                w = np.round(W[:, j], 3); 
                for v in np.unique(w[w > .004]): o.vertex_groups[j].add(np.nonzero(w == v)[0].tolist(), float(v), 'REPLACE')
            me['weighted'] = 1
        if n_ == 'top' and parent.scale[1] < 0: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = PRINT[dk_, 1]     # mirrored robots keep readable print
        md = o.modifiers.new('sk', 'ARMATURE'); md.object = ao; md.use_deform_preserve_volume = True

if a.light:                                                                        # quick look: lighter robots
    for l_, me_ in list(RL.items()):
        if len(me_.polygons) > 1500:
            o_ = bpy.data.objects.new('d', me_); S.collection.objects.link(o_); md = o_.modifiers.new('d', 'DECIMATE'); md.ratio = max(.06, 1500 / len(me_.polygons)); bpy.context.view_layer.update(); n_ = bpy.data.meshes.new_from_object(o_.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o_); RL[l_] = n_
S.render.fps = M['fps']; frames = np.arange(M['frames']); root = S.collection
J = json.load(open(HERE + '/cams_all.json')); CAM = J['cams'][a.shot]; O_ = J['obj']; NF = len(CAM['c']); f0, f1 = 0, NF - 1; FPS = 24000 / 1001; S.render.fps = 24; S.render.fps_base = 1.001
PX, PY = O_['PX'], O_['PY']; NR, NC = 24, 17; DL = {}; CUPOB = {}
slot = lambda r, n: (r * PX + .02, -n * PY + .77)                               # where the middle of bench n in row r stands
def dark(l):                                                                       # the same robot in a charcoal suit
    if l not in DL:
        DL[l] = RL[l].copy(); DL[l].materials.clear()
        for m in RL[l].materials: DL[l].materials.append(SUIT.get(m.name.split('#')[0].split('.')[0], m))
    return DL[l]
sm_, N_, L_, b_ = mat('suit', '#33373b', .42, 0, .15); noise_rough(N_, L_, b_, 60, .38, .5, .1); SUIT = dict(shell=sm_, waistcloth=CLOTH[1])
def key(ob, t, tr):                                                              # poses tr at film frames t
    q = tr[:, 3:7].copy(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; ob.rotation_mode = 'QUATERNION'; ac = bpy.data.actions.new('a'); ob.animation_data_create().action = ac
    for path, dat in (('location', tr[:, :3]), ('rotation_quaternion', q)):
        for k in range(dat.shape[1]): fc = ac.fcurves.new(path, index=k) if hasattr(ac, 'fcurves') else ac.fcurve_ensure_for_datablock(ob, path, index=k); fc.keyframe_points.add(len(t)); fc.keyframe_points.foreach_set('co', np.stack([t, dat[:, k]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(len(t), np.int32)); fc.update()
    if hasattr(ob.animation_data, 'action_slot') and ob.animation_data.action_slot is None: ob.animation_data.action_slot = ac.slots[0]
def play(ob, tr, start, fps=30.):                                                # a recording at its own rate, from its frame start on, real time
    a0 = max(0, int(start) - 3); b0 = min(len(tr), int(start + NF * fps / FPS) + 4); t = (np.arange(a0, b0) - start) * FPS / fps
    if len(t) < 2: a0 = len(tr) - 2; b0 = len(tr); t = np.array([0., 1.])
    key(ob, t, tr[a0:b0])
root = S.collection; crew = root
CUPAT = {}; PLAT = {}
cm = np.fromfile(HERE + '/cup_motion.bin', np.float32).reshape(CM['robots'], CM['frames'], len(CM['links']), 7)
PM = json.load(open(HERE + '/plate_motion.json')); pmo = np.fromfile(HERE + '/plate_motion.bin', np.float32).reshape(PM['robots'], PM['frames'], len(PM['links']), 7)
HAND_ = [l for l in RL if l.startswith('rh_')]; REST_ = {k: Matrix(v) for k, v in json.load(open(HERE + '/hand_rest.json')).items()}
def still_hand(l, col, parent, dk_):
    if l.startswith('left'):
        for h_ in HAND_: F_ = Matrix.Diagonal((1, -1, 1, 1)); o = bpy.data.objects.new('f', dark('lh_' + h_[3:]) if dk_ else RL['lh_' + h_[3:]]); col.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = F_ @ REST_[h_] @ F_
        return
    for h_ in HAND_: o = bpy.data.objects.new('f', dark(h_) if dk_ else RL[h_]); col.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = REST_[h_]
UNIT = {}
def unit_job(kind, n, start, dk_=False):                                         # a robot at work with its cup or plate, bench frame
    c = bpy.data.collections.new(f'{kind}{n}'); mm, inf = (cm, CM) if kind == 'c' else (pmo, PM); D_ = {}
    for b, l in enumerate(inf['links']):
        k = l if l in RL else 'rh_' + l
        if l == 'cup': o = bpy.data.objects.new('cup', None); c.objects.link(o); play(o, mm[n, :, b], start); CUPOB[c.name] = (o, kind, n)
        elif k in RL: o = bpy.data.objects.new(l, dark(k) if dk_ else RL[k]); c.objects.link(o); play(o, mm[n, :, b], start); D_[l] = o; l == 'left_wrist_side' and still_hand(l, c, o, dk_)
    dress(c, D_, None, dk_); return c
def unit_idle(m, dk_=False):                                                     # a robot that stands, its own origin between the feet, facing +x
    c = bpy.data.collections.new(f'i{m}'); r = M['robots'].index(f'idle_{m}'); tr = mo[r].copy(); p0 = tr[0, 0, :2].copy(); tr[:, :, :2] -= p0; D_ = {}
    for b, l in enumerate(M['bodies']):
        if l in RL: o = bpy.data.objects.new(l, dark(l) if dk_ else RL[l]); c.objects.link(o); play(o, tr[:, b], 40 * m if False else 0, 30.); D_[l] = o; l.endswith('wrist_side') and still_hand(l, c, o, dk_)
    dress(c, D_, None, dk_); return c
def place(c, x, y, yaw=0., z=0.): o = bpy.data.objects.new('u', None); o.instance_type = 'COLLECTION'; o.instance_collection = c; o.location = (x, y, z); o.rotation_euler = (0, 0, yaw); root.objects.link(o); return o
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
isdoor = lambda x: x[1] in ('door', 'steel', 'dark') and -.08 < x[3][0] < .0005 and abs(x[3][1] + .36) < .3 and x[3][2] > .45 and not (x[1] == 'steel' and abs(x[3][1] + .36) > .55)
DOORP = [x for x in ST['closed']['shapes'] if isdoor(x)]; ST['nodoor'] = dict(shapes=[x for x in ST['upper']['shapes'] if not (x[3][0] < -.3 and x[3][2] < .2) and not (x[3][2] > .5 and x[3][2] < .62)] + [x for x in ST['closed']['shapes'] if .5 < x[3][2] < .62 and x[3][0] > .05], dishes=[])
def tap_shapes():
    Q0 = (1., 0., 0., 0.); o = [(3, 'chrome', (.027, .040, 0), (.555, .35, .94), Q0), (3, 'chrome', (.0165, .115, 0), (.555, .35, 1.085), Q0), (3, 'chrome', (.008, .042, 0), (.555, .40, .955), (.7071, .7071, 0, 0))]; cx, cz, R_ = .455, 1.20, .10
    for k in range(14): a_ = math.pi * (k + .5) / 14; q_ = Quaternion((0, 1, 0), -(a_)); o.append((3, 'chrome', (.0165, R_ * math.pi / 28 + .0015, 0), (cx + R_ * math.cos(a_), .35, cz + R_ * math.sin(a_)), tuple(q_)))
    o.append((3, 'chrome', (.0165, .035, 0), (.355, .35, 1.165), Q0)); o.append((3, 'chrome', (.019, .03, 0), (.355, .35, 1.11), Q0)); return o
for k_ in ST: ST[k_]['shapes'] = [('sink' if False else x) for x in ST[k_]['shapes'] if not (x[1] == 'steel' and abs(x[3][1] - .35) < .06 and x[3][2] > .93)] + tap_shapes(); ST[k_]['shapes'] = [(x[0], 'sink', *x[2:]) if x[1] == 'steel' and .09 < x[3][1] < .62 and .70 < x[3][2] < .83 else x for x in ST[k_]['shapes']]
for k_ in ('closed', 'cup', 'nodoor'): ST[k_]['dishes'] = []
for k_ in ST: ST[k_]['shapes'] = [(x[0], 'dark', *x[2:]) if x[0] == 6 and x[1] == 'steel' and -.66 < x[3][1] < -.06 and x[3][0] > .2 and x[3][2] < .6 else x for x in ST[k_]['shapes']]
def inset(x):                                                                      # basin walls 2 mm inside the cut-out: they used to lie in one plane with the wood
    if x[1] != 'sink' or x[3][2] < .75: return x
    p_ = list(x[3])
    for i_, c_ in ((0, .31), (1, .35)):
        if x[2][i_] < .01: p_[i_] += .002 if p_[i_] < c_ else -.002
    return (x[0], x[1], x[2], p_, *x[4:])
for k_ in ST: ST[k_]['shapes'] = [inset(x) for x in ST[k_]['shapes']]
KM = {}
for st, D in ST.items():
    g = {}
    for t, mt, z, p, q in D['shapes']: g.setdefault((mt, 'b' if t == 6 else 'r'), []).append((z, p, q) if t == 6 else (z[0], z[1], p, q))
    KM[st] = [(k[0], boxes(v) if k[1] == 'b' else rods(v)) for k, v in g.items()] + [(k, dishes([d for d in D['dishes'] if d[0] == k])) for k in ('plate', 'cup', 'bowl') if any(d[0] == k for d in D['dishes'])]
    for _, m in KM[st]: m.materials.append(None); m.shade_smooth() if False else None
steel = mat('steel', '#d6d8d9', .30, 1., aniso=.4)[0]
def glow(n_, c_, e_): m_ = mat(n_, c_, .38); m_[3].inputs['Emission Color'].default_value = lin(c_); m_[3].inputs['Emission Strength'].default_value = e_; return m_
FIX = dict(steel=steel, chrome=mat('chrome', '#dfe1e2', .10, 1.)[0], sink=glow('sinksteel', '#d3d5d6' if False else '#8f9294', .03)[0], rack=mat('rack', '#c9ccce', .3, .85)[0], dark=mat('dark', '#17181a', .5)[0], plate=mat('ceramic', '#f1eee6', .12, 0, .6, sss=.05)[0], glaze=mat('glaze', '#e9e5dc', .14, 0, .6)[0])
CUPS = [mat('cup' + c, c, .2, 0, .5)[0] for c in ('#eceae6', '#eceae6', '#d9d6cf', '#3c4043')]; BOWL = [mat('bowl' + c, c, .25, 0, .4)[0] for c in ('#e9e7e2', '#b5452f', '#5b6165', '#e9e7e2')]
if not os.path.exists(T('oak_veneer_01_diff.jpg')): pbr = lambda name, *k, **q: mat(name, '#a3937e', .40)[0]
PANEL = [mat('white', '#f1f1ef', .36)[0]]; TOP = [pbr('oak', 'oak_veneer_01', 1.5, rough=(.3, .6), sat=.55, val=1.25, tint='#e6d9c6', flat=(.72, '#c2b6a6'))]
STEEL_DOOR = steel
TUM = dishes([('tumbler', (0, 0, 0), (1, 0, 0, 0))]); TUM.materials.append(CUPS[0])
PLT = dishes([('plate', (0, 0, 0), (1, 0, 0, 0))]); PLT.materials.append(FIX['plate']); PLCOL = [FIX['plate'], FIX['plate'], mat('plateblue', '#5d7f92', .15, 0, .6)[0], mat('platesand', '#d8c3a0', .15, 0, .6)[0]]
Q90 = (math.sqrt(.5), 0, 0, 0)                                                      # draining stand: base, two ridges, four posts, as in the physics
STM = [boxes([((.075, .05, .006), (0, 0, .006), I_)]) for I_ in [(1, 0, 0, 0)]][0]; STM.materials.append(FIX['steel']); QX = (math.sqrt(.5), math.sqrt(.5), 0, 0)
STR = rods([(.003, .033, (q, 0, .0219), QX) for q in (-.055, .055)] + [(.003, .032, (q, b, .041), (1, 0, 0, 0)) for q in (-.045, .045) for b in (-.021, .021)]); STR.materials.append(FIX['steel'])
def quad(n, v, m): o = bpy.data.objects.new(n, mesh(n, v, [[0, 1, 2, 3]])); o.data.materials.append(m); root.objects.link(o); return o
def put(n, L_, m, rod=False): me = (rods if rod else boxes)(L_); me.materials.append(m); o = bpy.data.objects.new(n, me); root.objects.link(o); return o
if os.path.exists(T('smooth_concrete_floor_diff.jpg')):
    fl, N, L, b = mat('floor', '#c9cac9', .3, 0, .2, coat_rough=.16); noise_rough(N, L, b, 1.1, .24, .46, 0, 8); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T('smooth_concrete_floor_diff.jpg')); t.projection = 'BOX'; c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.16,) * 3; L.new(c.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], t.inputs['Vector']); h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .1; h.inputs['Value'].default_value = 2.6; L.new(t.outputs[0], h.inputs['Color']); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .45; x.inputs[6].default_value = lin('#c6c8c8'); L.new(h.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
else: fl = mat('floor', '#8d9091', .3, 0, .2, coat_rough=.16)[0]
KB = {}
def bench(state, look_=0):                                                       # one bench as a collection
    if (state, look_) in KB: return KB[state, look_]
    c = bpy.data.collections.new(f'B{state}{look_}'); rg = random.Random(look_ * 7 + 3); door = STEEL_DOOR if rg.random() < .5 else PANEL[0]; cup = rg.choice(CUPS); bowl = rg.choice(BOWL)
    for k, m in KM[state]:
        ob = bpy.data.objects.new(k, m); c.objects.link(ob); ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = FIX.get(k) or dict(panel=PANEL[0], door=door, wood=TOP[0], cup=cup, bowl=bowl).get(k) or FIX['steel']
    KB[state, look_] = c; return c
rg = random.Random(11); WORK = a.shot in 'DEFG'; X0, X1, Y0, Y1, HZ = -2.76, (NR - 1) * PX + 5.5, -(NC - 1) * PY - 2.4, O_['YW'], 8.75; I = (1, 0, 0, 0)
JOBS_ = []; 
if WORK:
    for n in range(25): JOBS_.append((unit_job('c', n, rg.randint(0, 170), n % 9 == 4), 'cup', 'c', n)); JOBS_.append((unit_job('p', n, rg.randint(0, 220), n % 9 == 7), 'plate', 'p', n))
    for c, (e, kind, n) in CUPOB.items():
        ob = bpy.data.objects.new('dish', TUM if kind == 'c' else PLT); bpy.data.collections[c].objects.link(ob); ob.parent = e; ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = rg.choice(CUPS) if kind == 'c' else rg.choice(PLCOL)
    for u, st, k, n in JOBS_:
        if k == 'p':
            p = PM['cups'][n][:2]
            for m in (STM, STR): ob = bpy.data.objects.new('stand', m); u.objects.link(ob); ob.location = (p[0], p[1] - .0311, .9)
else: ID = [unit_idle(m) for m in range(6)]; IDD = [unit_idle(m, True) for m in (0, 3)]
# robots with a timetable of their own (dir/actors.py): recorded picture by picture for this shot
DARKS = dict(F=('7,8', '9,8'), G=('18,9',)); ACT = {}; AF = HERE + f'/actors_{a.shot}.npz'; FF = HERE + f'/film_{a.shot}.npz'; LF = HERE + '/film_lib.npz'
def glassmat():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.93, .97, .98, 1); b.inputs['Roughness'].default_value = .06; b.inputs['IOR'].default_value = 1.45; b.inputs['Alpha'].default_value = .27; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = .8; return m
LATER = []; GLAS = []
if os.path.exists(AF):
    AZ = np.load(AF); GLASS = glassmat(); DM = {}
    for t_, mt, z_, p_, q_ in DOORP: DM.setdefault((mt, 'b' if t_ == 6 else 'r'), []).append((z_, [p_[0] + .005, p_[1] + .36, p_[2] - .115], q_) if t_ == 6 else (z_[0], z_[1], [p_[0] + .005, p_[1] + .36, p_[2] - .115], q_))
    DM = [(k[0], boxes(v) if k[1] == 'b' else rods(v)) for k, v in DM.items()]; [m.materials.append(FIX.get(k) or STEEL_DOOR) for k, m in DM]
    TG = TUM.copy(); TG.materials.clear(); TG.materials.append(GLASS)
    for i_, me_ in enumerate(json.loads(str(AZ['meta']))):
        X = AZ[f'x{i_}']; u = bpy.data.collections.new(f'act{i_}'); e = bpy.data.objects.new('m', None); u.objects.link(e); k9 = me_.get('scale', 1.); e.scale = (k9, k9, k9); e0 = bpy.data.objects.new('m0', None); u.objects.link(e0); dk_ = me_['slot'] in (); tt = np.arange(len(X)) - 1.; D_ = {}
        for b, l in enumerate(me_['links']):
            k = l if l in RL else 'rh_' + l
            if l in ('cup', 'door') and 'things' in me_: continue
            if l == 'cup':
                if me_['kind'] == 'bowl': LATER.append((u, e, tt, X[:, b])); continue
                if me_['kind'] not in ('cup', 'plate'): continue
                o = bpy.data.objects.new('dish', TG if me_['kind'] == 'cup' else PLT); u.objects.link(o); o.parent = e; key(o, tt, X[:, b])
            elif l == 'door':
                for k_, m_ in DM: o = bpy.data.objects.new('door', m_); u.objects.link(o); o.parent = e; key(o, tt, X[:, b])
            elif k in RL: o = bpy.data.objects.new(l, dark(k) if dk_ else RL[k]); u.objects.link(o); o.parent = e; key(o, tt, X[:, b]); D_[l] = o
        dress(u, D_, e, dk_)
        for th_ in me_.get('things', ()):
            X_ = AZ[f'x{i_}_{th_}']
            if th_ == 'bowl': LATER.append((u, e0, tt, X_))
            elif th_ == 'glass': GLAS.append((u, e0, tt, X_))
            else:
                for k_, m_ in DM: o = bpy.data.objects.new('door', m_); u.objects.link(o); o.parent = e0; key(o, tt, X_)
        if 'stand' in me_:
            for m_ in (STM, STR): o = bpy.data.objects.new('stand', m_); u.objects.link(o); o.location = (*me_['stand'][:2], .9); o.rotation_euler = (0, 0, me_['stand'][2])
        ACT[me_['slot']] = (u, dict(turn='closed', door='nodoor', bowl='cup', cup='cup', plate='cup')[me_['kind']])
def film_unit(name, X, links, mirror=False, dk_=False, start=0., k9=1.):
    u = bpy.data.collections.new(name); e = bpy.data.objects.new('m', None); u.objects.link(e); e.scale = (k9, -k9 if mirror else k9, k9); tt = np.arange(len(X)) - 1. - start; D_ = {}
    for b, l in enumerate(links):
        k = l if l in RL else 'rh_' + l
        if k in RL: o = bpy.data.objects.new(l, dark(k) if dk_ else RL[k]); u.objects.link(o); o.parent = e; key(o, tt, X[:, b]); D_[l] = o
    dress(u, D_, e, dk_); return u
LIB = []
if os.path.exists(FF):
    FZ = np.load(FF)
    for i_, me_ in enumerate(json.loads(str(FZ['meta']))):
        if me_['slot'] in ACT and me_.get('kind') == 'film': continue
        ACT[me_['slot']] = (film_unit(f'fm{i_}', FZ[f'x{i_}'], me_['links'], me_['mirror'], me_['slot'] in DARKS.get(a.shot, ()), k9=me_.get('scale', 1.)), me_.get('state', 'cup'))
        for th_ in me_.get('things', ()): e0 = bpy.data.objects.new('m0', None); ACT[me_['slot']][0].objects.link(e0); LATER.append((ACT[me_['slot']][0], e0, np.arange(len(FZ[f'x{i_}_{th_}'])) - 1., FZ[f'x{i_}_{th_}']))
if os.path.exists(LF) and a.shot in 'DEFG':
    FZ = np.load(LF); NEED = dict(D=229, E=461, F=128, G=153)[a.shot]; rl_ = random.Random(3)
    for i_, me_ in enumerate(json.loads(str(FZ['meta']))):
        X = FZ[f'x{i_}'].astype(np.float32)
        for v_ in range(2 if a.shot != 'E' else 1): LIB.append((film_unit(f'lb{i_}_{v_}', X, me_['links'], False, (i_ + v_) % 9 == 4, start=rl_.uniform(0, max(0, len(X) - NEED - 4)), k9=me_.get('scale', 1.)), me_.get('state', 'cup'), None, None))
def wavy(R_=.135, n=96, wv=14):
    V, F = [], []; pr = [(0, .006), (.55, .006), (.62, .008), (.80, .016), (1., .030), (.985, .034), (.78, .021), (.60, .013), (0, .012)]
    for r_, z_ in pr:
        for i in range(n): t_ = 2 * math.pi * i / n; k_ = 1 + (.045 * math.cos(wv * t_) if r_ > .9 else 0); V.append((R_ * r_ * k_ * math.cos(t_), R_ * r_ * k_ * math.sin(t_), z_ + (.006 * math.cos(wv * t_) if r_ > .9 else 0)))
    for j in range(len(pr) - 1): F += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    m = mesh('wavy', V, F); m.shade_smooth(); return m
def lath(pr, name):
    n = 64; V = [(r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), z_) for r_, z_ in pr for i in range(n)]; F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(pr) - 1) for i in range(n)]; m = mesh(name, V, F); m.shade_smooth(); return m
PG = glassmat() if 'glassmat' in globals() else FIX['glaze']; WAVY = wavy(); BWL = lath([(0, .003), (.035, .003), (.036, 0), (.041, 0), (.043, .006), (.066, .022), (.079, .048), (.083, .070), (.080, .071), (.075, .048), (.062, .026), (.038, .012), (0, .010)], 'bwl'); TMB = lath([(0, .001), (.034, .001), (.037, .004), (.041, .095), (.0385, .095), (.035, .012), (0, .010)], 'tmb'); FLT = lath([(0, .002), (.07, .002), (.072, 0), (.078, .004), (.128, .020), (.127, .023), (.076, .010), (0, .008)], 'flt')
cer = {c_: mat('cer' + c_, c_, .16, 0, .6)[0] for c_ in ('#ece7dc', '#e4e2de', '#8f2a1c', '#55595c', '#27406b', '#1f3a38', '#c2512f', '#caa7a4')}
def put_on(c, me_, m_, x, y, z=.9, rz=0.): o = bpy.data.objects.new('prop', me_); c.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m_
for me_ in (WAVY, BWL, TMB, FLT): me_.materials.append(None)
for u_, e_, t_, X_ in LATER: o = bpy.data.objects.new('dish', BWL); u_.objects.link(o); o.parent = e_; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = cer['#ece7dc']; key(o, t_, X_)
for u_, e_, t_, X_ in GLAS: o = bpy.data.objects.new('dish', TMB); u_.objects.link(o); o.parent = e_; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = PG; key(o, t_, X_)
SETS = []; LONE = {('F', r_, n_) for r_ in (0, 1, 2) for n_ in range(17)} | {('F', 3, 9)}
def pset(name, L_): c = bpy.data.collections.new(name); [put_on(c, *q_) for q_ in L_]; SETS.append(c)
C_ = cer
pset('s0', [(WAVY, C_['#ece7dc'], .17, -.42), (BWL, C_['#8f2a1c'], .17, -.42, .91), (TMB, PG, .30, -.34), (TMB, PG, .30, -.24), (BWL, C_['#55595c'], .40, -.40), (TMB, PG, .47, -.52)])
pset('s1', [(WAVY, C_['#ece7dc'], .16, -.42), (BWL, C_['#e4e2de'], .16, -.42, .91), (FLT, C_['#27406b'], .40, -.45), (BWL, C_['#e4e2de'], .40, -.45, .915), (TMB, PG, .33, -.26), (TMB, PG, .43, -.26)])
pset('s2', [(WAVY, C_['#ece7dc'], .20, -.40), (TMB, PG, .17, -.40, .914), (TMB, PG, .26, -.41, .914), (BWL, C_['#55595c'], .42, -.36), (FLT, C_['#1f3a38'], .50, -.60)])
pset('s3', [(FLT, C_['#c2512f'], .22, -.40), (BWL, C_['#e4e2de'], .22, -.40, .912), (WAVY, C_['#ece7dc'], .42, -.62), (TMB, PG, .45, -.30)])
pset('s4', [(FLT, C_['#e4e2de'], .25, -.36), (BWL, C_['#27406b'], .30, -.62), (TMB, PG, .16, -.60)])
pset('w0', [(FLT, C_['#caa7a4'], .24, -.20), (WAVY, C_['#ece7dc'], .20, -.62)]); pset('w1', [(FLT, C_['#c2512f'], .20, -.20), (BWL, C_['#e4e2de'], .22, -.62)]); pset('f48', [(FLT, C_['#caa7a4'], .285, -.172)]); pset('f58', [(FLT, C_['#c2512f'], .17, -.19), (WAVY, C_['#ece7dc'], .18, -.63)]); pset('g0', [(WAVY, C_['#ece7dc'], .15, -.50), (TMB, PG, .10, -.545, .914), (BWL, C_['#55595c'], .36, -.40), (FLT, C_['#1f3a38'], .47, -.20)])
def dress(kind, r, n):
    q = (r * 7 + n * 3) % 5; return SETS[q] if kind in ('closed', 'nodoor') else bpy.data.collections['g0'] if a.shot == 'G' else bpy.data.collections['f48'] if (a.shot, r, n) == ('F', 4, 8) else bpy.data.collections['f58'] if (a.shot, r, n) == ('F', 5, 8) else bpy.data.collections[f'w{(r + n) % 2}']
BDARK = {(18, 11), (17, 11), (15, 11)}; BY_ = {12: .65, 11: .66, 10: .73, 9: .69}      # shot B: who wears the dark suit and how far each row stands from the tap, read from the film
CP = np.array(CAM['c']); near = lambda x, y: np.hypot(CP[:, 0] - x, CP[:, 1] - y).min()
for r in range(NR):
    for n in range(NC):
        x, y = slot(r, n); lone = (a.shot, r, n) in LONE; g_ = ACT.get(f'{r},{n}') or (ACT.get((r * 3 + n * 5) % 8) if a.shot == 'C' else None)
        if g_: place(g_[0], x, y); place(bench(g_[1], rg.randint(0, 3)), x, y); place(dress(g_[1], r, n), x, y)
        elif lone: place(bench('cup', 0), x, y)
        elif WORK: u, st, k, m = rg.choice(LIB or JOBS_); place(u, x, y); place(bench(st, rg.randint(0, 3)), x, y)
        else:
            yaw = float(os.environ.get('BYAW', '-.05')) if a.shot == 'B' else 0.; dk_ = rg.random() < .1; pk_ = (rg.choice(IDD) if dk_ else rg.choice(ID)); j_ = (rg.uniform(-.03, .03), rg.uniform(-.05, .05), rg.uniform(-.06, .06)); B_ = a.shot == 'B'; pk_ = rg.choice(IDD) if B_ and (r, n) in BDARK else rg.choice(ID) if B_ and r > 14 else pk_; o = place(pk_, x - .69 + j_[0], y + (BY_.get(n, .67) if B_ else .60) + j_[1] * (.2 if B_ and r > 16 else 1.), yaw + j_[2]); o.scale = (K_, K_, K_); a.shot == 'C' and [(setattr(o, 'rotation_euler', (0, 0, o.rotation_euler[2] + (math.pi / 2 if f_ else 0))), o.keyframe_insert('rotation_euler', frame=(20, 78)[f_])) for f_ in (0, 1)]; place(bench('closed', rg.randint(0, 3)), x, y); place(dress('closed', r, n), x, y)

quad('floor', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], fl); XM, YM = (X0 + X1) / 2, (Y0 + Y1) / 2; LX, LY = (X1 - X0) / 2, (Y1 - Y0) / 2
put('joints', [((.004, LY, .0004), (x, YM, .0004), I) for x in np.arange(X0 + 5, X1, 5.2)] + [((LX, .004, .0004), (XM, y, .0004), I) for y in np.arange(Y0 + 4, Y1, 5.8)], mat('joint', '#8b8d8e', .8)[0])
wall = mat('wall', '#f7f8f8', .7)[0]; black = mat('blackwall', '#1d2023', .6)[0]; iron = mat('iron', '#17191b', .42)[0]; galv, N, L, b = mat('galv', '#a9adb0', .42, .8); noise_rough(N, L, b, 40, .34, .5); seam = mat('seam', '#c4c6c7', .8)[0]; whitesteel = mat('whitesteel', '#d9dbdc', .5)[0]
quad('w+y', [(X0, Y1, 0), (X1, Y1, 0), (X1, Y1, HZ + .5), (X0, Y1, HZ + .5)], wall); quad('w-y', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, HZ + .5), (X0, Y0, HZ + .5)], wall); quad('w+x', [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, HZ + .5), (X1, Y0, HZ + .5)], wall); quad('w-x', [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, HZ + .5), (X0, Y0, HZ + .5)], wall)
put('black', [((.04, 20.2, 3.75), (X0 + .05, -17.6, 3.75), I)], black); put('blacktop', [((.05, 20.2, .10), (X0 + .06, -17.6, 7.55), I)], iron)
put('seams', [((.006, .004, HZ / 2), (x, sy, HZ / 2), I) for x in np.arange(X0 + 3.6, X1, 3.6) for sy in (Y0 + .004, Y1 - .004)] + [((.004, .006, HZ / 2), (X1 - .004, y, HZ / 2), I) for y in np.arange(Y0 + 3.6, Y1, 3.6)], seam); put('bseams', [((.004, .010, 3.75), (X0 + .094, y, 3.75), I) for y in np.arange(-34.2, 2, 7.6)], mat('bseam', '#0c0d0e', .6)[0])
bx = .64; gapn = [-n * PY - .475 for n in range(-0, NC)]                          # the gap in front of bench n's dishwasher end
rowx = [r * PX for r in range(NR)]; sc = .70
put('screens', [((.012, LY - .6, .085), (x + sc, YM, z), I) for x in rowx for z in (.42, .61)] + [((.05, LY - .6, .008), (x + sc + .045, YM, .705), I) for x in rowx], iron)
put('posts', [((.02, .02, .40), (x + sc + .034, y + d, .40), I) for x in rowx for y in gapn for d in (.45, PY - .75)] + [((.06, .05, .004), (x + sc + .04, y + d, .004), I) for x in rowx for y in gapn for d in (.45, PY - .75)], galv)
dock = [((.36, .23, .018), (-.02, 0, .018), I), ((.30, .19, .016), (-.02, 0, .05), I), ((.045, .035, .60), (.26, 0, .64), I), ((.035, .06, .05), (.24, 0, 1.20), I), ((.11, .016, .016), (.10, .13, 1.235), I), ((.11, .016, .016), (.10, -.13, 1.235), I), ((.018, .145, .02), (.21, 0, 1.235), I), ((.012, .045, .16), (.285, 0, 1.36), I), ((.03, .012, .13), (.20, 0, 1.02), I)]
dk = boxes(dock); dk.materials.append(mat('dock', '#141618', .38, 0, .15)[0]); lamp = boxes([((.004, .10, .004), (-.33, 0, .068), I)]); gm = bpy.data.materials.new('green'); gm.use_nodes = True; gb = gm.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value = (.05, .9, .45, 1); gb.inputs['Emission Strength'].default_value = 3; lamp.materials.append(gm)
cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.bevel_resolution = 2
for k in range(3):
    sp = cu.splines.new('NURBS'); rg = random.Random(k); P_ = [(.26, .03 * k, .5), (.33, .06 + .05 * k, .2), (.36, .1, .02)] + [(.40 + .14 * math.cos(t * 1.1 + k), .32 + .16 * math.sin(t * 1.1 + k) + .02 * t, .012 + .004 * k) for t in range(9)] + [(.5, .62 + .1 * k, .02), (.52, .75, .3)]; sp.points.add(len(P_) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for q_, p_ in zip(sp.points, P_): q_.co = (*p_, 1)
cu.materials.append(mat('cable', '#111213', .5)[0])
font = bpy.data.fonts.load(glob.glob(bpy.utils.resource_path('LOCAL') + '/datafiles/fonts/Inter.woff2')[0])
def text(t, loc, rot, size, m, al='CENTER', sp=1., ext=0.): c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = font; c.size = size; c.align_x = al; c.align_y = 'CENTER'; c.space_character = sp; c.extrude = ext; c.materials.append(m); o = bpy.data.objects.new('t', c); o.location = loc; o.rotation_euler = rot; root.objects.link(o); return o
ink = mat('ink', '#4c5054', .6)[0]; R90 = math.pi / 2
# dock: slimmer and lower, as in the real hall
dk.clear_geometry(); d2 = boxes([((.36, .23, .018), (-.02, 0, .018), I), ((.30, .19, .016), (-.02, 0, .05), I), ((.028, .024, .50), (.26, 0, .55), I), ((.03, .05, .045), (.245, 0, 1.03), I), ((.11, .012, .012), (.13, .12, 1.065), I), ((.11, .012, .012), (.13, -.12, 1.065), I), ((.016, .13, .016), (.22, 0, 1.065), I)]); d2.materials.append(bpy.data.materials['dock']); dk = d2
LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
for r, x in enumerate(rowx):
    for n, y in enumerate(gapn):
        for m in (dk, lamp, cu):
            if (a.shot == 'B' and r > 18) or (a.shot in 'CG' and 15 < r < 20): continue
            o = bpy.data.objects.new('dock', m); o.location = (x + 1.44, y, 0); o.rotation_euler = (0, 0, math.pi); root.objects.link(o)
        text(f"{LET[NR - r]}{n + 1}", (x + 1.30, y - .68, .002), (0, 0, math.pi), .30, ink)
em = bpy.data.materials.new('tube'); em.use_nodes = True; eb = em.node_tree.nodes['Principled BSDF']; eb.inputs['Base Color'].default_value = (1, 1, 1, 1); eb.inputs['Emission Color'].default_value = (.93, .97, 1., 1); eb.inputs['Emission Strength'].default_value = 11.
TY_ = (-6.9, -18.1, -29.9); tubes = [(x + .86, y) for x in rowx for y in TY_ if not (a.shot == 'B' and x > 61) and not (a.shot in 'CG' and y == TY_[2] and 56 < x < 58)]; H1 = 7.45
put('tubes', [(.026, (H1 - .3) / 2, (x + dx, y, (H1 + .3) / 2), I) for x, y in tubes for dx in (-.055, .055)], em, True); put('tubeback', [((.021, .021, H1 / 2 + .1), (x, y, H1 / 2 + .1), I) for x, y in tubes] + [((.06, .035, .03), (x, y, z), I) for x, y in tubes for z in (.29, 2.7, 5.1, H1)] + [((.07, .07, .006), (x, y, .006), I) for x, y in tubes], galv)
colx = [8.4, 24.6, 39.2, 54.5, 70.]; coly = [-7.0, -18.7, -29.8]; H = [((.13, .012, HZ / 2), (0, .13, HZ / 2), I), ((.13, .012, HZ / 2), (0, -.13, HZ / 2), I), ((.012, .13, HZ / 2), (0, 0, HZ / 2), I)]; put('columns', [(z, (p[0] + x, p[1] + y, p[2]), q) for x in colx for y in coly if (x, y) != (8.4, -29.8) for z, p, q in H], iron)
rk = [((.30, .015, 1.05), (0, .285, 1.08), I), ((.30, .015, 1.05), (0, -.285, 1.08), I), ((.30, .30, .015), (0, 0, 2.12), I), ((.30, .30, .03), (0, 0, .05), I), ((.012, .27, 1.02), (.27, 0, 1.08), I)] + [((.25, .235, .036), (.0, 0, .30 + .098 * k), I) for k in range(18) if k not in (3, 4, 11)]
rkm = boxes(rk); rkm.materials.append(iron); led = boxes([((.003, .004, .004), (-.252, -.2 + .03 * k, .30 + .098 * u), I) for u in range(18) if u not in (3, 4, 11) for k in range(3 + u % 4)]); lm = bpy.data.materials.new('led'); lm.use_nodes = True; q_ = lm.node_tree.nodes['Principled BSDF']; q_.inputs['Emission Color'].default_value = (.4, .75, 1, 1); q_.inputs['Emission Strength'].default_value = 5; led.materials.append(lm)
for x, y in ((colx[2], coly[0]), (colx[2], coly[1])):
    for m in (rkm, led): o = bpy.data.objects.new('rack', m); o.location = (x + .35, y - .1, 0); o.rotation_euler = (0, 0, R90); root.objects.link(o)
# roof: quilted white deck, joists along the hall, dark girders across it, trays over the lights
dm, N, L, b = mat('deck', '#eceeef', .42, .25); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 5; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .16; L.new(nz.outputs['Fac'], bu.inputs['Height']); L.new(bu.outputs['Normal'], b.inputs['Normal']); quad('deck', [(X0, Y0, HZ + .42), (X0, Y1, HZ + .42), (X1, Y1, HZ + .42), (X1, Y0, HZ + .42)], dm)
jm = mat('joist', '#4a4d50', .5)[0]; chord, web = [], []
for y in np.arange(Y0 + .9, Y1, 1.86):
    chord += [((LX, .022, .018), (XM, y, HZ + z), I) for z in (-.22, .36)]; n = int((X1 - X0) / .6)
    web += [(.010, .40, (X0 + .3 + .6 * k, y, HZ + .07), tuple(Quaternion((0, 1, 0), (1 if k % 2 else -1) * .80))) for k in range(n)]
put('chords', chord, jm); put('webs', web, jm, True); put('girders', [((.10, LY, .20), (x, YM, HZ - .30), I) for x in colx], mat('girder', '#3a2f2c', .5)[0])
put('bridging', [((.012, LY, .012), (x, YM, HZ + z), I) for x in np.arange(X0 + 2, X1, 3.9) for z in (-.18, .3)], jm)
put('trays', [((LX, .012, .05), (XM, y + d, HZ - .62), I) for y in TY_ for d in (-.22, .22)] + [((.012, .22, .008), (x, y, HZ - .66), I) for y in TY_ for x in np.arange(X0, X1, .30)], galv)
put('pipes', [(.045, LX, (XM, y, HZ - .45), tuple(Quaternion((0, 1, 0), R90))) for y in (-2.2, -13.0, -24.4, -36.0)], galv, True)
sk = bpy.data.materials.new('sky'); sk.use_nodes = True; q_ = sk.node_tree.nodes['Principled BSDF']; q_.inputs['Emission Color'].default_value = (.95, .98, 1., 1); q_.inputs['Emission Strength'].default_value = a.sky
so = put('skylights', [((.9, .9, .01), (x, y, HZ - 1.6), I) for x in np.arange(X0 + 4, X1, 5.2) for y in np.arange(Y0 + 3, Y1, 5.58)], sk); so.visible_camera = so.visible_glossy = so.visible_shadow = False
# signs: say what this is; same places and sizes as the signs of the real hall
def fit(o, w, h): bpy.context.view_layer.update(); d = o.dimensions; o.scale = (w / d[0], h / d[1], 1) if h else (w / d[0],) * 2 + (1,)
sg = text('SIMULATION', ((O_['letters'][0][0] + O_['letters'][1][0]) / 2, Y1 - .03, (O_['letters'][0][2] + O_['letters'][2][2]) / 2), (R90, 0, 0), 2.1, mat('sign', '#3a3e42', .5)[0], sp=1.25, ext=.01); fit(sg, O_['letters'][1][0] - O_['letters'][0][0], None)
wh = mat('signw', '#e4e6e7', .5)[0]; lp = O_['loop']; s2 = text('IN SIMULATION', (X0 + .12, (lp[0][1] + lp[1][1]) / 2, (lp[0][2] + lp[2][2]) / 2), (R90, 0, R90), 1.4, wh, sp=1.05, ext=.01); fit(s2, lp[1][1] - lp[0][1], None); text('Reinforcement Learning', (X0 + .12, lp[3][1], (lp[3][2] + lp[4][2]) / 2), (R90, 0, R90), .44, wh, al='LEFT', ext=.01)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.9, .95, 1, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .35
# ---------- camera: the measured path
C = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', C); root.objects.link(cam); S.camera = cam; cam.rotation_mode = 'QUATERNION'; C.sensor_width = 36; C.lens = CAM['f'] / 1920 * 36; C.clip_start = .05; C.clip_end = 300
FOC = dict(A=(14, 11.), B=(5.5, 10.), C=(3.6, 6.), D=(2.6, 8.), E=(16, 11.), F=(12.6, 9.), G=(5.2, 5.))[a.shot]; C.dof.use_dof = True; C.dof.focus_distance, C.dof.aperture_fstop = FOC; pq = None
for f in range(-1, NF + 1):
    k = min(max(f, 0), NF - 1); Rm = Matrix(CAM['R'][k]); q = (Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1))) @ Rm).transposed().to_quaternion()
    if pq and pq.dot(q) < 0: q.negate()
    pq = q; cam.location = CAM['c'][k]; cam.rotation_quaternion = q; cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
# ---------- render
if hasattr(S, 'node_tree'):
    S.use_nodes = True; ct = S.node_tree; ct.nodes.clear(); rl = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare'); co = ct.nodes.new('CompositorNodeComposite')
    try: gl.glare_type = 'BLOOM'
    except Exception: gl.glare_type = 'FOG_GLOW'
    for k, v in (('Threshold', 3.), ('Strength', .10), ('Size', .3)):
        if k in gl.inputs: gl.inputs[k].default_value = v
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); hs = ct.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = .55; ct.links.new(gl.outputs['Image'], hs.inputs['Image']); ct.links.new(hs.outputs['Image'], co.inputs['Image'])
R = S.render; R.engine = 'CYCLES'; cy = S.cycles; 
bind(); MASKED = 0
for o_ in bpy.data.objects:
    if o_.type == 'MESH' and (o_.data.name[:2] in ('R_', 'G_') or o_.name.split('.')[0] in ('dish', 'door', 'cup')): o_.pass_index = 1; MASKED += 1
if bpy.app.version < (5, 0):                                                    # a second picture says where robots are; only the still hall is averaged over neighbours
    S.view_layers[0].use_pass_object_index = True; S.use_nodes = True; NT = S.node_tree; NT.nodes.clear(); r_ = NT.nodes.new('CompositorNodeRLayers'); c_ = NT.nodes.new('CompositorNodeComposite'); NT.links.new(r_.outputs['Image'], c_.inputs['Image']); i_ = NT.nodes.new('CompositorNodeIDMask'); i_.index = 1; NT.links.new(r_.outputs['IndexOB'], i_.inputs[0]); f_ = NT.nodes.new('CompositorNodeOutputFile'); os.makedirs(a.out + '/mask', exist_ok=True); f_.base_path = a.out + '/mask'; f_.format.file_format = 'PNG'; f_.format.color_mode = 'BW'; f_.file_slots[0].path = a.shot + '_'; NT.links.new(i_.outputs[0], f_.inputs[0])
if not a.cpu:
    P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'OPTIX'; P.get_devices()
    for d in P.devices: d.use = d.type == 'OPTIX'
cy.device = 'CPU' if a.cpu else 'GPU'
if a.cpu: S.render.threads_mode = 'FIXED'; S.render.threads = a.cpu
cy.samples = a.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .004; cy.adaptive_min_samples = 48; cy.seed = 0; cy.use_animated_seed = True; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'ACCURATE'; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_use_gpu = not a.cpu; cy.max_bounces = a.bounce; cy.diffuse_bounces = 4; cy.glossy_bounces = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; cy.use_light_tree = True
R.use_persistent_data = True; R.use_motion_blur = not a.stills; R.motion_blur_shutter = .15 if a.shot == 'B' else .45; R.resolution_x, R.resolution_y, R.resolution_percentage = 1920, 1080, a.res; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Very High Contrast'; S.view_settings.exposure = EXPO
R.image_settings.file_format = 'JPEG' if a.stills else 'PNG'; R.image_settings.quality = 92; R.image_settings.compression = 40; fr = range(f0, f1 + 1, 1) if not a.frames else range(a.frames[0], a.frames[1] + 1, a.frames[2])
print('objects', len(bpy.data.objects)); os.makedirs(a.out, exist_ok=True)
for f in fr:
    o = f'{a.out}/{a.shot}_{f:04d}' + ('.jpg' if a.stills else '.png')
    if os.path.exists(o): continue
    t0_ = __import__('time').time(); S.frame_set(f); t1_ = __import__('time').time(); R.filepath = o; bpy.ops.render.render(write_still=True); print('T', f, round(t1_ - t0_, 2), round(__import__('time').time() - t1_, 2), flush=True)
