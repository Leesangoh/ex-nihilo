"""film_v9 -> film_v10: two moving hands, robots at the film's size beside the kitchen, things handled follow the film"""
import subprocess; subprocess.run(['python3','mk9.py'],check=True)
s=open('v4/film_v9.py').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:80],s.count(a)); s=s.replace(a,b,n)
rep("\ndef cloth(name, color","""
def flipped(me, name):                                                             # the left hand is the right one mirrored
    m = me.copy(); m.name = 'R_' + name; co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); co[1::3] *= -1; m.vertices.foreach_set('co', co); m.flip_normals(); m.update(); return m
RL['left_wrist_side'] = flipped(RL['right_wrist_side'], 'left_wrist_side')
for l in [x for x in RL if x.startswith('rh_')]: RL['lh_' + l[3:]] = flipped(RL[l], 'lh_' + l[3:])
K_ = 1.09                                                                          # the hall is drawn in the film's size; the robot is 1/1.09 of the film's, so it is drawn larger here instead of shrinking the hall

def cloth(name, color""")
rep("def still_hand(l, col, parent, dk_):\n    for h_ in HAND_:","def still_hand(l, col, parent, dk_):\n    if l.startswith('left'):\n        for h_ in HAND_: F_ = Matrix.Diagonal((1, -1, 1, 1)); o = bpy.data.objects.new('f', dark('lh_' + h_[3:]) if dk_ else RL['lh_' + h_[3:]]); col.objects.link(o); o.parent = parent; o.matrix_parent_inverse = Matrix(); o.matrix_basis = F_ @ REST_[h_] @ F_\n        return\n    for h_ in HAND_:")
rep("REST_ = {k: Matrix(v) for k, v in CM['rest'].items()}","REST_ = {k: Matrix(v) for k, v in json.load(open(HERE + '/hand_rest.json')).items()}")
rep("D_[l] = o; l == 'right_wrist_side' and still_hand","D_[l] = o; l.endswith('wrist_side') and still_hand")
rep("play(o, mm[n, :, b], start); D_[l] = o\n","play(o, mm[n, :, b], start); D_[l] = o; l == 'left_wrist_side' and still_hand(l, c, o, dk_)\n")
rep("SUIT = dict(shell=sm_)","SUIT = dict(shell=sm_, waistcloth=CLOTH[1])")
rep("ARM_ = {}; PEND = []\n","ARM_ = {}; PEND = []\nwc_ = cloth('waistcloth', '#c8c7c4'); me = RL['waist_yaw']; [me.materials.__setitem__(i_, wc_) for i_ in range(len(me.materials))]; co_ = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', co_.ravel()); s_ = 1.0 + .055 * np.clip((co_[:, 2] - .0) / .13, 0, 1) ** 1.3; co_[:, 0] *= s_; co_[:, 1] *= s_; me.vertices.foreach_set('co', co_.ravel()); me.update()      # the suit goes on over the waist\n")
rep("SETS = []\n","SETS = []; LONE = {('F', r_, n_) for r_ in (0, 1, 2) for n_ in range(17)} | {('F', 3, 9)}\n")
rep("lone = (a.shot, r, n) == ('F', 4, 8)","lone = (a.shot, r, n) in LONE")
# robots with a timetable of their own
rep("e.scale = (1, -1 if me_['mirror'] else 1, 1); dk_ = me_['slot'] in ()","k9 = me_.get('scale', 1.); e.scale = (k9, k9, k9); e0 = bpy.data.objects.new('m0', None); u.objects.link(e0); dk_ = me_['slot'] in ()")
rep("            if l == 'cup':\n                if me_['kind'] == 'bowl'","            if l in ('cup', 'door') and 'things' in me_: continue\n            if l == 'cup':\n                if me_['kind'] == 'bowl'")
rep("        dress(u, D_, e, dk_)\n        if 'stand' in me_:","""        dress(u, D_, e, dk_)
        for th_ in me_.get('things', ()):
            X_ = AZ[f'x{i_}_{th_}']
            if th_ == 'bowl': LATER.append((u, e0, tt, X_))
            elif th_ == 'glass': GLAS.append((u, e0, tt, X_))
            else:
                for k_, m_ in DM: o = bpy.data.objects.new('door', m_); u.objects.link(o); o.parent = e0; key(o, tt, X_)
        if 'stand' in me_:""")
rep("LATER = []\n","LATER = []; GLAS = []\n")
rep("def film_unit(name, X, links, mirror=False, dk_=False, start=0.):","def film_unit(name, X, links, mirror=False, dk_=False, start=0., k9=1.):")
rep("u.objects.link(e); e.scale = (1, -1 if mirror else 1, 1); tt = np.arange(len(X)) - 1. - start","u.objects.link(e); e.scale = (k9, -k9 if mirror else k9, k9); tt = np.arange(len(X)) - 1. - start")
rep("me_['slot'] in DARKS.get(a.shot, ()))","me_['slot'] in DARKS.get(a.shot, ()), k9=me_.get('scale', 1.))")
rep("start=rl_.uniform(0, max(0, len(X) - NEED - 4)))","start=rl_.uniform(0, max(0, len(X) - NEED - 4)), k9=me_.get('scale', 1.))")
rep("cer['#ece7dc']; key(o, t_, X_)\n","cer['#ece7dc']; key(o, t_, X_)\nfor u_, e_, t_, X_ in GLAS: o = bpy.data.objects.new('dish', TMB); u_.objects.link(o); o.parent = e_; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = PG; key(o, t_, X_)\n")
rep("yaw + rg.uniform(-.06, .06)); a.shot == 'C'","yaw + rg.uniform(-.06, .06)); o.scale = (K_, K_, K_); a.shot == 'C'")
rep("pset('g0', [(WAVY, C_['#ece7dc'], .34, -.36), (TMB, PG, .30, -.36, .914), (TMB, PG, .385, -.37, .914), (BWL, C_['#55595c'], .47, -.58), (FLT, C_['#1f3a38'], .24, -.60)])","pset('g0', [(WAVY, C_['#ece7dc'], .15, -.50), (TMB, PG, .10, -.545, .914), (BWL, C_['#55595c'], .36, -.40), (FLT, C_['#1f3a38'], .47, -.20)])")
rep("k9=me_.get('scale', 1.)), me_.get('state', 'cup'))\nif os.path.exists(LF)","k9=me_.get('scale', 1.)), me_.get('state', 'cup'))\n        for th_ in me_.get('things', ()): e0 = bpy.data.objects.new('m0', None); ACT[me_['slot']][0].objects.link(e0); LATER.append((ACT[me_['slot']][0], e0, np.arange(len(FZ[f'x{i_}_{th_}'])) - 1., FZ[f'x{i_}_{th_}']))\nif os.path.exists(LF)")
rep("pset('w0', [(FLT, C_['#caa7a4'], .40, -.36), (WAVY, C_['#ece7dc'], .42, -.64)]); pset('w1', [(FLT, C_['#c2512f'], .42, -.34), (BWL, C_['#e4e2de'], .42, -.62)])","pset('w0', [(FLT, C_['#caa7a4'], .24, -.20), (WAVY, C_['#ece7dc'], .20, -.62)]); pset('w1', [(FLT, C_['#c2512f'], .20, -.20), (BWL, C_['#e4e2de'], .22, -.62)]); pset('f48', [(FLT, C_['#caa7a4'], .285, -.172)]); pset('f58', [(FLT, C_['#c2512f'], .17, -.19), (WAVY, C_['#ece7dc'], .18, -.63)])")
rep("bpy.data.collections['g0'] if a.shot == 'G' else","bpy.data.collections['g0'] if a.shot == 'G' else bpy.data.collections['f48'] if (a.shot, r, n) == ('F', 4, 8) else bpy.data.collections['f58'] if (a.shot, r, n) == ('F', 5, 8) else")
rep("b.inputs['Alpha'].default_value = .38","b.inputs['Alpha'].default_value = .27")
open('v4/film_v10.py','w').write(s)
