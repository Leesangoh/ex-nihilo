"""python r.py VIEW MODE OUT W H SPP : cover pictures of the README, straight from the exported CAD model (built.json)"""
import bpy,sys,json,re,base64,math,numpy as np
from mathutils import Vector
VIEW,MODE,OUT=sys.argv[1:4]; W,H,SPP=map(int,sys.argv[4:7]); A='WORK/'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=bpy.context.collection
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=24; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03
S.render.resolution_x,S.render.resolution_y=W,H; S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.055,.07,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
lin=lambda c: tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def mat(n,col,metal=0,rough=.45,coat=0,alpha=1,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(col),1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.15
    if emit: b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=emit
    if alpha<1:                                        # glass-like shell: clear in the middle, brighter towards the edges
        N=m.node_tree; t=N.nodes.new('ShaderNodeBsdfTransparent'); x=N.nodes.new('ShaderNodeMixShader'); l=N.nodes.new('ShaderNodeLayerWeight'); l.inputs[0].default_value=.35; q=N.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.55; q.inputs[2].default_value=alpha
        N.links.new(l.outputs['Facing'],q.inputs[0]); N.links.new(q.outputs[0],x.inputs[0]); N.links.new(t.outputs[0],x.inputs[1]); N.links.new(b.outputs[0],x.inputs[2]); N.links.new(x.outputs[0],N.nodes['Material Output'].inputs[0])
    return m
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in (1,3,5))
COP=mat('copper',(.98,.45,.16),.7,.32,.3,1,.38); GL=mat('shell',(.62,.70,.80),0,.35,0,.03); BONE=mat('bone',(.55,.58,.62),.9,.32); DARK=mat('dark',(.10,.105,.115),.3,.45); BRD=mat('board',(.05,.30,.17),0,.4,.3)
M={}
def own(c):
    if c not in M:
        r,g,b=hx(c); lum=(r+g+b)/3
        M[c]=mat(c,(r,g,b),0 if lum>.75 or lum<.35 else .85,.36 if lum>.75 else .48 if lum<.35 else .32,.3 if lum>.75 else 0)
    return M[c]
SKIN=re.compile(r'chest_(front|back$|wing|door$|back_door$)|_knit|hip_(seat|fill|band)|thigh_(plate|lid)|shin_plate|calf_cover|forearm_plate|elbow_(plate|cap)|knee_cap|head_b$|head_b_(blade|glass)|^neck$|neck_line|ankle_(cuff|patch)|^foot$|^sole$|shoulder_front_cap|hand_.*(shell|pad|web|muscle|cover$)|hand_thumb_base|waist_(door|panel)|abdomen|stop_guard|l_trim_')
FRAME=re.compile(r'^(torso|thigh|shin|upper_arm|forearm|pelvis|arm_top|shoulder_(ball|neck|cap)|wrist_sleeve|hip_cup|elbow_motor_cover|arm_plate.*|hip_link)$')
MOT=re.compile(r'^(motor_|l_(body|front|cover|mid|carrier2|trim)$)'); BO=re.compile(r'board|computer$|power_boards')
j=json.load(open(A+'built.json')); use=dict(re.findall(r'use (\w+) = part\("(\w+)\.part"',open(A+'hardware/robot/source/main.asm.txt').read())); ME={}; info={}
FING=re.compile(r'_(knuckle|motor|muscle)')
for b in j['bodies']:
    k=b['id'].split('#')[-1]; p=use.get(k.split('[')[0],k)
    if p.endswith('_room') or p in ('hip_plugs','lift_eyes'): continue
    skin,mo,fr=bool(SKIN.search(p)),bool(MOT.match(p)),bool(FRAME.match(p))
    if MODE=='full' and (p.startswith(('set_','pin_','sph_','bush_','csk','joint_'))): continue
    if MODE=='xray': m=COP if mo else GL if skin or fr else BRD if BO.search(p) else BONE if p.startswith(('ank','knee','elbow','waist','hip','rod','ball','ring','wr','neck','foot','hand','needle')) else DARK
    else: m=own(b['color'])
    s=j['shapes'][b['shape']]; T=np.array(b['matrix'],float).reshape(4,4).T
    v=np.frombuffer(base64.b64decode(s['positions']),np.float32).reshape(-1,3).astype(float); r=base64.b64decode(s['indices']); f=np.frombuffer(r,np.uint32); f=f if len(f)%3==0 and f.max()<len(v) else np.frombuffer(r,np.uint16).astype(np.uint32); f=f.reshape(-1,3)
    n=np.frombuffer(base64.b64decode(s['normals']),np.float32).reshape(-1,3)@T[:3,:3].T; v=(v@T[:3,:3].T+T[:3,3])/1000; f=f if np.linalg.det(T[:3,:3])>0 else f[:,::-1]
    me=bpy.data.meshes.new(k); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(n.tolist()); me.materials.append(m)
    o=bpy.data.objects.new(k,me); C.objects.link(o)
    if mo or p in('l_body',): info[k]=(p,)
def area(loc,to,e,sx,sy,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=col; l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; o=bpy.data.objects.new('a',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
VV=dict(bust=((.0,-6.2,1.33),(0,0,1.285),0,.82),full=((0,-9,.95),(0,0,.80),0,1.76),three=((2.6,-6.0,1.25),(0,0,.80),0,1.76))[VIEW]
c=np.array(VV[1])
area((-2.2,-3.2,3.0),c,150,1.6,1.6); area((2.9,.9,1.6),c,170,.5,2.6,(.72,.85,1)); area((-2.9,1.0,1.5),c,150,.5,2.6,(1,.78,.58)); area((1.6,-3.6,.5),c,28,2,2,(.8,.88,1)); area((0,1.6,3.1),c,60,2.2,.6)
cam=bpy.data.cameras.new('c'); CO=bpy.data.objects.new('c',cam); C.objects.link(CO); S.camera=CO; CO.location=VV[0]; CO.rotation_euler=(Vector(VV[1])-Vector(VV[0])).to_track_quat('-Z','Y').to_euler(); cam.sensor_fit='VERTICAL'; d=(Vector(VV[1])-Vector(VV[0])).length; cam.sensor_height=24; cam.lens=24*d/VV[3]
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update(); P={}
for k in info:
    o=bpy.data.objects[k]; q=sum((o.matrix_world@Vector(x) for x in o.bound_box),Vector())/8; u=wc(S,CO,q); P[k]=(info[k][0],round(u.x*W),round((1-u.y)*H))
json.dump(P,open(OUT+'.json','w')); S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
