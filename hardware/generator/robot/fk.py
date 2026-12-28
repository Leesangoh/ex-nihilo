import json,re,base64,numpy as np
B=lambda s,t:np.frombuffer(base64.b64decode(s),t)
T5='WORK/tmp5931/'
D=json.load(open(T5+'zero.json')); DROP=None
H,SX,WZ=92,180,992
X,Y,Z=np.array([1.,0,0]),np.array([0,-1.,0]),np.array([0,0,1.])
# name: parent joint, axis (CAD frame), point
J={'waist_yaw':(None,Z,(0,0,930)),'waist_roll':('waist_yaw',Y,(0,0,WZ)),'waist_pitch':('waist_roll',X,(0,0,WZ)),'neck_yaw':('waist_pitch',Z,(0,0,1380))}
for s,k in(('left',1),('right',-1)):
    h,a=H*k,SX*k
    c=[('hip_pitch',None,X,(h,0,830)),('hip_roll','hip_pitch',Y,(h,0,830)),('hip_yaw','hip_roll',Z,(h,0,740)),('knee','hip_yaw',X,(h,0,460)),('ankle_pitch','knee',X,(h,0,90)),('ankle_roll','ankle_pitch',Y,(h,0,90)),
       ('shoulder_pitch','waist_pitch',X,(a,0,1290)),('shoulder_roll','shoulder_pitch',Y,(a,0,1290)),('shoulder_yaw','shoulder_roll',Z,(a,0,1160)),('elbow','shoulder_yaw',X,(a,0,1020)),('wrist_yaw','elbow',Z,(a,0,880)),('wrist_pitch','wrist_yaw',X,(a,0,770)),('wrist_side','wrist_pitch',Y,(a,0,770))]
    for n,p,ax,pt in c: J[f'{s}_{n}']=(None if p is None else (p if p=='waist_pitch' else f'{s}_{p}'),ax,pt)
asm=open('WORK/cad-5931/project/main.asm.txt').read()
LIM={n:(float(a),float(b)) for n,a,b in re.findall(r'joint (\w+) = revolute\([^\n]*limit: (-?[\d.]+)\.\.(-?[\d.]+) deg',asm)}
AT={n:float(a) for n,a in re.findall(r'joint (\w+) = revolute\([^\n]*at: (-?[\d.]+) deg',asm)}
# which link a body belongs to: walk the fixed / follower joints of the assembly
edges=re.findall(r'joint (\w+) = (\w+)\(([\w\[\]]+)\.\w+, ([\w\[\]]+)\.\w+',asm)
par={}
for n,k,a,b in edges: par[b]=(a,n)
def link(b):
    while True:
        if b=='pelvis': return 'pelvis'
        a,n=par[b]
        if n in J: return n
        b=a
bodies=[]
for b in D['bodies']:
    n=b['id'].split('#')[-1]; s=D['shapes'][b['shape']]; V=B(s['positions'],'<f4').reshape(-1,3).astype(float); T=B(s['indices'],'<u4').reshape(-1,3).astype(int); M=np.array(b['matrix'],float).reshape(4,4).T
    V=V@M[:3,:3].T+M[:3,3]
    if n=='pelvis': DROP=M[2,3]
    if np.linalg.det(M[:3,:3])<0: T=T[:,::-1]
    bodies.append([n,link(n),V,T,b['grams'],b['file']])
for b in bodies: b[2]=b[2]-[0,0,DROP]
def rot(ax,deg):
    a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def fk(q):
    P={'pelvis':(np.eye(3),np.zeros(3))}
    def get(n):
        if n in P: return P[n]
        p,ax,pt=J[n]; R,t=get(p) if p else P['pelvis']; r=rot(ax,q.get(n,0)); pt=np.array(pt,float)
        P[n]=(R@r,t+R@(pt-r@pt)); return P[n]
    for n in J: get(n)
    return P
def pt(P,l,v): R,t=P[l]; return np.asarray(v)@R.T+t
