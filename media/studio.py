"""blender -b -P studio.py -- SCENE OUT_DIR [W H SPP STEP] : the moving pictures of the README, drawn from the CAD (npz made by step2npz.py and stress2npz.py)"""
import bpy,sys,os,json,math,numpy as np
from mathutils import Matrix,Vector,Quaternion
A=sys.argv[sys.argv.index('--')+1:]; SC,OUT=A[:2]; W,H,SPP,STEP=(list(map(int,A[2:]))+[960,540,96,1][len(A)-2:])[:4]; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=bpy.context.collection
S.render.engine='CYCLES'; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='OPTIX'; P.get_devices(); [setattr(d,'use',True) for d in P.devices]; S.cycles.device='GPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.denoiser='OPTIX'; S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=12
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=W,H,100; S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.use_persistent_data=True
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.055,.065,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
def srgb(c): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
MT={}
def mat(c,cut=False,name=None):
    k=(tuple(np.round(c,3)),cut)
    if k in MT: return MT[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; r,g,bl=c; lum=(r+g+bl)/3; sat=max(c)-min(c); L=srgb(c)
    if sat>.35 and r>.6: b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.28; L=srgb((.88,.50,.27))
    elif lum>.45 and lum<.87 and sat<.06: b.inputs['Metallic'].default_value=.95; b.inputs['Roughness'].default_value=.30
    elif lum>=.87: b.inputs['Roughness'].default_value=.38; b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.2
    elif lum<.4 and sat<.08: b.inputs['Metallic'].default_value=.5; b.inputs['Roughness'].default_value=.42; L=tuple(x*1.5 for x in L)
    else: b.inputs['Roughness'].default_value=.45
    b.inputs['Base Color'].default_value=(*L,1)
    if cut:                                                          # everything with world x > 0 is taken away, what one then sees from inside is painted as a cut face
        g_=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); N.links.new(g_.outputs['Position'],s.inputs[0]); t=N.nodes.new('ShaderNodeMath'); t.operation='GREATER_THAN'; t.inputs[1].default_value=0; N.links.new(s.outputs[0],t.inputs[0]); tr=N.nodes.new('ShaderNodeBsdfTransparent'); e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*[x*.75 for x in L],1); e.inputs[1].default_value=.55; a=N.nodes.new('ShaderNodeMixShader'); N.links.new(g_.outputs['Backfacing'],a.inputs[0]); N.links.new(b.outputs[0],a.inputs[1]); N.links.new(e.outputs[0],a.inputs[2]); d=N.nodes.new('ShaderNodeMixShader'); N.links.new(t.outputs[0],d.inputs[0]); N.links.new(a.outputs[0],d.inputs[1]); N.links.new(tr.outputs[0],d.inputs[2]); N.links.new(d.outputs[0],N.nodes['Material Output'].inputs[0])
    MT[k]=m; return m
class Part: pass
def load(f,cut=False,K=.001,R=np.eye(3),shift=(0,0,0),skip=()):
    """parts of one CAD file; R turns the CAD axes into the scene's"""
    z=np.load(f'{HERE}/{f}.npz'); M=json.loads(str(z['meta'])); L=[]; ME={}
    for m in M:
        v,fa=z[f"v{m['mesh']}"],z[f"f{m['mesh']}"]
        if not len(v) or any(s in m['name'] for s in skip): continue
        T=np.array(m['T']); q=((v@T[:,:3].T+T[:,3])@R.T+np.array(shift))*K; c=(q.min(0)+q.max(0))/2; me=bpy.data.meshes.new(m['name']); me.from_pydata((q-c).tolist(),[],(fa if np.linalg.det(T[:,:3])>0 else fa[:,::-1]).tolist()); me.polygons.foreach_set('use_smooth',[True]*len(fa)); me.set_sharp_from_angle(angle=math.radians(28)); me.materials.append(mat(m['color'] or (.6,.62,.65),cut)); o=bpy.data.objects.new(m['name'],me); C.objects.link(o); p=Part(); p.o,p.c,p.name,p.path,p.lo,p.hi=o,c,m['name'],m['path'],q.min(0),q.max(0); p.group=(m['path'][1] if len(m['path'])>1 else m['name']); o.location=c; L.append(p)
    return L
def area(loc,to,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=col; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=bpy.data.objects.new('a',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def lights(s,c=(0,0,0),k=1.):
    c=np.array(c); e=k*s*s
    area(c+s*np.array([-1.6,-2.2,2.2]),c,s*1.6,95*e); area(c+s*np.array([2.6,-.6,1.2]),c,s*.6,70*e,(.80,.90,1),s*2.2); area(c+s*np.array([-2.4,1.6,.8]),c,s*.5,85*e,(1,.82,.66),s*2.2); area(c+s*np.array([.6,2.2,2.6]),c,s*1.2,80*e); area(c+s*np.array([0,-2.4,-1.2]),c,s*1.6,14*e)
cam=bpy.data.cameras.new('c'); cam.lens=70; cam.clip_start=.001; CO=bpy.data.objects.new('c',cam); C.objects.link(CO); S.camera=CO
def look(p,to,lens=70): CO.location=p; CO.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
ease=lambda u: (lambda u:u*u*u*(u*(6*u-15)+10))(min(max(u,0),1))
def shoot(n,f):
    for k in range(0,n,STEP):
        q=f'{OUT}/{k:03d}.png'
        if os.path.exists(q): continue
        f(k,n); S.render.filepath=q; bpy.ops.render.render(write_still=True)
def spin(p,axis,ang,at):                                                             # turn a part about a line through 'at'
    M=Matrix.Translation(Vector(at))@Matrix.Rotation(ang,4,Vector(axis))@Matrix.Translation(-Vector(at)); return M
Y2X=np.array([[0,-1.,0],[1,0,0],[0,0,1]])                                            # motor L: output side (-y) to +x
def stationL(p):
    """place of a part of motor L on the line when taken apart, along the axis"""
    n=p.group
    if 'heat pad' in n: return -2.4
    if 'stop bumper' in n: return 3.45
    if 'countersunk' in n and p.c[0]<.014: return -1.85
    T=[('copper coloured ring of the rear cover',-3.15),('rear cover',-2.7),('drive circuit',-2.1),('power terminal cover',-3.1),('terminal',-2.4),('thin M4 nut',-2.4),('wire channel',-1.6),('wire guide',-1.4),('CAN',-2.4),('motor housing',-1.55),('61803',-1.75),('motor encoder',-1.0),('motor shaft',-.55),('rotor disc',-.85),('iron ring behind',-.85),('42 magnets',-.85),('winding temperature',.12),('winding',0),('stator core',0),('clamp washer for stator',.35),('stage 1 ring',.75),('stage 1 planet',1.02),('K7x10',1.02),('688',.9),('middle support plate',.45),('61805',1.25),('stage 1 carrier',1.35),('output encoder magnet',1.6),('output encoder chip',1.6),('stage 2 ring',1.95),('spacer ring',2.15),('stage 2 planet',2.28),('K10x14',2.28),('planet pin',2.28),('61800',2.5),('output carrier',2.55),('crossed roller',3.05),('gear housing',3.65),('copper coloured clamp',4.1)]
    for a,s in T:
        if a in n: return s
    if 'dowel pin' in n: return .75 if p.c[0]<.045 else 1.95
    if 'countersunk' in n: return -.7 if p.c[0]<.03 else 4.4
    if 'socket head' in n: return (-3.3 if p.c[0]<.02 and np.hypot(p.c[1],p.c[2]-.07)>.05 else .35 if p.c[0]<.032 else 4.35) if np.hypot(p.c[1],p.c[2]-.07)>.02 or 1 else 0
    return 0
if SC=='motor_build':
    L=load('mL',R=Y2X); lights(.42,(.04,0,.07),.8); st=np.array([stationL(p) for p in L]); D=.062
    def f(k,n):
        for p,s in zip(L,st): d=.20*(s+3.3)/7.7; e=1-ease((k/(n-1)-.04-(.20-d))/.70); p.o.location=Vector(p.c)+Vector((s*D*e,0,0))
        e=1-ease((k/(n-1)-.1)/.75); az=math.radians(-52+26*(1-e)); r=.50+.68*e; to=Vector((.044+.03*e,0,.066)); look(to+Vector((math.sin(-az)*r*(1 if 1 else 0),-math.cos(az)*r,.20*r+.03)),to,62)
    shoot(64,f)
if SC=='motor_run':
    L=load('mL',R=Y2X,skip=('cover','board','terminal','nut','cover','channel','housing','countersunk','socket head','washer','chip','support plate','dowel pin')); lights(.40,(.04,0,.07),.8); st=[]; ax=(1,0,0); c0=(0,0,.07)
    gl=bpy.data.materials.new('clear'); gl.use_nodes=True; b_=gl.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(.55,.75,.95,1); b_.inputs['Roughness'].default_value=.15; b_.inputs['Alpha'].default_value=.22
    for p in L:
        if 'ring gear' in p.group and 'between' not in p.group: p.o.data.materials[0]=gl
    ST={'winding':-1.0,'stator core':-1.0,'winding temperature sensor':-1.0,'motor shaft with stage 1 sun gear 18T':-.55,'rotor disc':-2.3,'iron ring behind the magnets':-2.3,'42 magnets':-2.3,'motor encoder magnet':-2.4,'stage 1 ring gear 66T':.35,'stage 1 carrier with stage 2 sun gear':1.15,'output encoder magnet ring':2.0,'stage 2 ring gear 83T':1.75,'spacer ring between ring gear and bearing':2.05,'output carrier':3.1,'crossed roller bearing':3.55,'copper coloured clamp ring':4.1}
    def f(k,n):
        th=math.radians(300)*(1-math.cos(math.pi*k/(n-1)))/2*1.6; c1=th/(1+66/18); c2=c1/(1+83/21)
        for p in L:
            g=p.group; s=ST.get(g,.35 if ('stage 1 planet' in g or 'K7x10' in g or '688' in g) else 1.75 if ('stage 2 planet' in g or 'K10x14' in g or 'planet pin' in g) else -2.6 if '61803' in g else .75 if '61805' in g else 2.7); X=Matrix.Translation((s*.040,0,0)); a=0; own=None
            if g in('motor shaft with stage 1 sun gear 18T','rotor disc','iron ring behind the magnets','42 magnets','motor encoder magnet'): a=th
            elif g=='stage 1 carrier with stage 2 sun gear' or 'stage 1 planet' in g or 'K7x10' in g: a=c1; own=(-66/24*c1) if 'stage 1 planet' in g else None
            elif g in('output carrier','output encoder magnet ring') or 'planet pin' in g or 'stage 2 planet' in g or 'K10x14' in g: a=c2; own=(-83/31*c2) if 'stage 2 planet' in g else None
            M=X@spin(p,ax,a,c0)
            if own is not None: M=M@spin(p,ax,own,p.c)
            p.o.matrix_world=M@Matrix.Translation(Vector(p.c))
        to=Vector((.063,0,.066)); az=math.radians(40); r=.74; look(to+Vector((math.sin(az)*r,-math.cos(az)*r,.24)),to,68)
    shoot(48,f)
if SC=='motor_family':
    Z2=np.array([[1.,0,0],[0,0,-1],[0,1,0]]); X=0; G=[]                              # their axis z to -y (towards the camera)
    for f_,gap,Rm in (('mL',0,np.eye(3)),('mF',30,Z2),('mM',26,Z2),('mS',24,Z2),('mXS',22,Z2),('mW',24,np.eye(3)),('mPa',22,Z2),('mFi',18,Z2)):
        z=np.load(f'{HERE}/{f_}.npz'); L=load(f_,R=Rm); lo=np.min([p.lo for p in L],0); hi=np.max([p.hi for p in L],0); c=(lo+hi)/2; X+=gap*.001+(hi-lo)[0]/2; G.append((L,Vector((c[0],c[1],lo[2])),X,hi-lo)); X+=(hi-lo)[0]/2
    print('PLACES',[(round(g[2]-X/2,4),[round(float(v),4) for v in g[3]]) for g in G]); lights(.55,(0,0,.05),.7)
    def f(k,n):
        a=2*math.pi*k/n
        for L,c,x,s in G:
            M=Matrix.Translation((x-X/2,0,0))@Matrix.Rotation(math.radians(28)+a,4,'Z')@Matrix.Translation(-c)
            for p in L: p.o.matrix_world=M@Matrix.Translation(Vector(p.c))
        look((0,-1.22,.36),(0,0,.056),62)
    shoot(60,f)
if SC=='wrist_run':
    L=load('mW',cut=True); lights(.10,(-.01,0,.016),.9); SL=('screw','piston'); names=sorted({p.group for p in L}); print('W',names)
    RO=('rotor','magnet','nut','balls')
    def f(k,n):
        d=.0025*math.sin(2*math.pi*k/n); a=2*math.pi*d/.001
        for p in L:
            g=p.group; M=Matrix.Identity(4)
            if g in('W screw','W screw rod','W ball screw') or ('screw' in g and 'balls' not in g) or 'piston' in g: M=Matrix.Translation((0,0,d))
            elif 'rotor' in g or 'magnet' in g: M=spin(p,(0,0,1),a,(0,0,0))
            elif g=='W screw balls': M=Matrix.Translation((0,0,d/2))@spin(p,(0,0,1),a/2,(0,0,0))
            p.o.matrix_world=M@Matrix.Translation(Vector(p.c))
        look((.160,-.058,.040),(-.002,0,.0165),52)
    shoot(40,f)
if SC=='robot_build':
    L=load('robot'); lights(1.25,(0,0,.85),1.35); w.node_tree.nodes['Background'].inputs[1].default_value=1.6; area((-2.2,2.6,1.6),(0,0,.8),1.,420,(.75,.87,1),2.6); area((2.2,2.6,1.6),(0,0,.8),1.,420,(1,.88,.75),2.6)
    SH=('shell','shell','shell','cloth','chest plate','back plate','lid','visor','shoe','sole','microphone','head','pad','membrane','plug','door','cuff','neck copper line','shin','forearm','thigh','upper arm'); IN=('knee plate','connecting rod','crank','screw','screw','post','pin')
    skin=lambda p: any(s in p.name for s in SH) and not any(s in p.name for s in IN)
    rs=np.random.default_rng(3); T0=[]
    for p in L:
        h=p.c[2]/1.6; p.sk=skin(p); hand=('hand' in p.path[-1] if p.path else False); p.t=(.52+.26*h if p.sk else .02+.42*h)+rs.uniform(0,.03); r=np.array([p.c[0],p.c[1],0]); r=r/(np.linalg.norm(r)+.03); p.d=Vector(r*(.42 if p.sk else .30)+np.array([0,(-.5 if p.c[1]<.0 else .5) if p.sk else 0,.10 if p.sk else .22]))
    def f(k,n):
        u=k/(n-1)*1.06; B=Matrix.Rotation(math.radians(-150+190*ease(k/(n-1))),4,'Z')
        for p in L:
            e=1-ease((u-p.t)/.16); p.o.hide_render=e>.995; p.o.matrix_world=B@Matrix.Translation(Vector(p.c)+p.d*e)
        look((0,-5.6,1.15),(0,0,.80),92 if H>W else 62)
    shoot(96,f)
if SC=='hand_build':
    L=load('hand'); lights(.24,(0,-.02,.08),.85); c0=np.array([-.005,-.03,.075])
    for p in L:
        m='motor' in (p.path[1] if len(p.path)>1 else p.name); q=p.c-c0; out=np.array([q[0]*1.0,0,q[2]*.75]); y=(-.085 if 'pad' in p.name or 'camera' in p.name or 'copper ring' in p.name else .085 if 'shell' in p.name else 0); y+=(.05 if 'shell' in p.name else 0)+(-.05 if m else 0); p.d=Vector(out*(1.0 if not m else .75)+np.array([0,y,0]))
    def f(k,n):
        e=ease(k/(n-1)); a=math.radians(-35+40*e)
        for p in L: p.o.matrix_world=Matrix.Rotation(a,4,'Z')@Matrix.Translation(Vector(p.c)+p.d*e)
        look((0,-.80-.24*e,.16),(0,0,.084+.010*e),78)
    shoot(44,f)
if SC=='hand_xray':
    L=load('hand'); lights(.24,(0,-.02,.08),.85); lo=np.min([p.lo for p in L],0); hi=np.max([p.hi for p in L],0); c=(lo+hi)/2; print('BOX',lo,hi); SH=[]
    S.cycles.transparent_max_bounces=24
    def new(col,al=1,me=0,ro=.35):
        m=bpy.data.materials.new('n'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Alpha'].default_value=al; b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ro; return m,b
    sh,bs=new(srgb((.93,.91,.87))); pd,bp=new((.03,.032,.036)); mo,bm=new((.95,.30,.04),1,.25,.35); bm.inputs['Emission Color'].default_value=(.95,.25,.03,1)
    for p in L:
        if 'motor' in p.name: p.o.data.materials[0]=mo
        elif any(s in p.name for s in('shell','mount')) and 'twist' not in p.name: p.o.data.materials[0]=sh
        elif any(s in p.name for s in('shell','pad','membrane','sleeve')): p.o.data.materials[0]=pd
    print('motors',sum('motor' in p.name for p in L))
    def f(k,n):
        e=ease((k-8)/14)*(1-ease((k-n+14)/13)); bs.inputs['Alpha'].default_value=1-.95*e; bp.inputs['Alpha'].default_value=1-.95*e; bm.inputs['Emission Strength'].default_value=.35*e; a=math.radians(-25+360*k/n)
        for p in L: p.o.matrix_world=Matrix.Translation(Vector((0,0,c[2])))@Matrix.Rotation(a,4,'Z')@Matrix.Translation(Vector(p.c)-Vector(c))
        look((0,-.86,c[2]+.12),(0,0,c[2]),112)
    shoot(80,f)
if SC.startswith('stress_'):
    z=np.load(f'{HERE}/{SC}.npz'); X=z['x']*.001; U=z['u']*.001; s=z['s']/float(z['yield_'])/.6; T=z['t']; c=(X.min(0)+X.max(0))/2; size=np.linalg.norm(X.max(0)-X.min(0)); X=X-c; me=bpy.data.meshes.new('s'); me.from_pydata(X.tolist(),[],T.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(T)); me.set_sharp_from_angle(angle=math.radians(35)); o=bpy.data.objects.new('s',me); C.objects.link(o); at=me.attributes.new('s','FLOAT','POINT'); m=bpy.data.materials.new('s'); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; a_=N.nodes.new('ShaderNodeAttribute'); a_.attribute_name='s'; r=N.nodes.new('ShaderNodeValToRGB'); N.links.new(a_.outputs['Fac'],r.inputs[0]); E=r.color_ramp; CR=[(0,(.10,.17,.55)),(.2,(.06,.45,.75)),(.4,(.10,.68,.48)),(.6,(.75,.80,.15)),(.8,(.95,.45,.06)),(1,(.80,.05,.05))]
    while len(E.elements)<len(CR): E.elements.new(.5)
    for e_,(q,cc) in zip(E.elements,CR): e_.position=q; e_.color=(*[x**2.2 for x in cc],1)
    N.links.new(r.outputs[0],b.inputs['Base Color']); N.links.new(r.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.45; b.inputs['Roughness'].default_value=.7; b.inputs['Specular IOR Level'].default_value=.25; me.materials.append(m); g=float(z['gain']); Q=Matrix([list(v) for v in z['view']]).to_4x4(); o.matrix_world=Q; ext=np.abs((X@np.array(z['view']).T)); lights(size*.8,(0,0,0),.42)
    def f(k,n):
        e=(1-math.cos(math.pi*k/(n-1)))/2; me.vertices.foreach_set('co',(X+U*g*e).astype(np.float32).ravel()); at.data.foreach_set('value',np.clip(s*e,0,1).astype(np.float32)); me.update(); d=size*2.05; look((0,-d,0),(0,0,0),62)
    shoot(26,f)

if SC in('hand_move','hand_pinch'):
    z=np.load(f'{HERE}/{SC}.npz'); M=json.loads(str(z['meta'])); P_=z['P']; OB=[]; 
    def hx(c): return [int(c[i:i+2],16)/255 for i in (1,3,5)]
    for i,(l,c,kd,nm) in enumerate(M):
        me=bpy.data.meshes.new(nm); me.from_pydata(z[f'v{i}'].tolist(),[],z[f'f{i}'].tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(30)); c=hx(c); me.materials.append(mat([.93,.91,.87] if min(c)>.8 else [.2,.21,.23])); o=bpy.data.objects.new(nm,me); C.objects.link(o); OB.append((o,l))
    G=Matrix.Rotation(math.radians(float(os.environ.get('HZ','68'))),4,'Z')@Matrix.Rotation(math.pi,4,'X'); A_=np.concatenate([z[f'v{i}']@P_[0][l][:,:3].T+P_[0][l][:,3] for i,(l,_,_,_) in enumerate(M)]); A_=A_@np.array(G)[:3,:3].T; c=(A_.min(0)+A_.max(0))/2; print('BOX',A_.min(0),A_.max(0)); lights(.24,c,.85)
    def f(k,n):
        for o,l in OB: o.matrix_world=G@Matrix(np.vstack([P_[k][l],[0,0,0,1]]).tolist())
        look((c[0]+.18,c[1]-.80,c[2]+.10),(c[0]-.012,c[1],c[2]-.002),122)
    shoot(len(P_),f)
