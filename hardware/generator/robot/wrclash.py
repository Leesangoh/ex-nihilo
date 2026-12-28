"""clash of the whole wrist drive over yaw, pitch, side with exact kinematics and solid booleans. body matrices of --built are the zero pose"""
import os,sys,json,base64,re,numpy as np,trimesh,math
sys.path.insert(0,'WORK/wmotor')
import manifold3d as mf
from w_final import K,z0
F=os.environ.get('BJ','WORK/tmpwr/b.json'); O=np.array([float(x) for x in os.environ.get('WO','200,0,770').split(',')]); FAST='fast' in sys.argv
B=lambda s,t:np.frombuffer(base64.b64decode(s),t)
d=json.load(open(F)); M={}
ONLY=None
for b in d['bodies']:
    n=b['id'].split('#')[-1]; s=d['shapes'][b['shape']]; V=B(s['positions'],'<f4').reshape(-1,3).astype(float); T=B(s['indices'],'<u4').reshape(-1,3)
    if re.match(os.environ.get('SKIP','^$'),n): continue
    A=np.array(b['matrix'],float).reshape(4,4).T; V=V@A[:3,:3].T+A[:3,3]-O
    if np.linalg.det(A[:3,:3])<0: T=T[:,::-1]
    cc=(V.min(0)+V.max(0))/2
    if abs(cc[0])>75 or abs(cc[1])>110 or cc[2]>250 or cc[2]<-260: continue
    if os.environ.get('HANDS') and not re.match(r'(.*_l$|wr_|w_screw|motor_w|set_wr|ball_35|wrist_knit)',n): continue
    m=trimesh.Trimesh(V,T,process=True); m.merge_vertices(digits_vertex=5)
    M[n]=mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    if M[n].is_empty(): 
        parts=[mf.Manifold(mf.Mesh(np.asarray(q.vertices,np.float32),np.asarray(q.faces,np.uint32))) for q in m.split(only_watertight=False)]; M[n]=mf.Manifold.compose([q for q in parts if not q.is_empty()]) if parts else M[n]
        if M[n].is_empty(): print('no solid',n)
def grp(n):
    if n.startswith(('forearm','elbow','m_xs','wr_ring','wr_plugs','set_wr_wall','set_wr_xs','ball_35')): return 'fix'
    k=re.search(r'\[(\d)\]',n); k=int(k.group(1)) if k else 0
    if n.startswith(('wr_piston','w_screw','wr_key','wr_pin4','wr_ball7')): return f'slide{k%2}'
    if n.startswith('wr_rod_p'): return 'rod0'
    if n.startswith('wr_rod_m'): return 'rod1'
    if n.startswith(('wrist_ball','wr_bush5')) : return 'cross'
    if n.startswith(('hand_ball','wrist_frame','wr_ball10','wr_horn','wr_axle_y')) or HANDX(n): return 'hand'
    return 'turn'
HANDX=lambda n:False
EX=os.environ.get('HANDS','')
if EX: HANDX=lambda n:n.startswith(tuple(EX.split(',')))
G={n:grp(n) for n in M}
SOFT=('wrist_knit','forearm_plate')
Rx=lambda t:np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]); Ry=lambda t:np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]]); Rz=lambda t:np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
def align(a,b,):   # rotation turning direction a to b, no twist about x
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b); v=np.cross(a,b);c=a@b; k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+k+k@k/(1+c)
_,L0,U0=K.pose(0,0); fl=np.array([1,-1,1])
def poses(p,d):   # K's frame has y flipped: robot pose (p about +x, side about +y) = K with p-> -p, side -> side
    R=Rx(math.radians(p))@Ry(math.radians(d)); _,lo,up=K.pose(-p,d); lo=lo*fl; up=up*fl; l0=L0*fl; u0=U0*fl
    assert np.allclose((R@l0[1]),lo[1],atol=1e-6),(R@l0[1],lo[1])
    I=np.eye(3); o={'turn':(I,np.zeros(3)),'fix':(I,np.zeros(3)),'cross':(Rx(math.radians(p)),np.zeros(3)),'hand':(R,np.zeros(3))}
    for k,i in((0,1),(1,0)):
        o[f'slide{k}']=(I,np.array([0,0,up[i][2]-u0[i][2]])); Q=align(l0[i]-u0[i],lo[i]-up[i]); o[f'rod{k}']=(Q,up[i]-Q@u0[i])
    return o
def tf(m,R,t): return m.transform(np.c_[R,t])
def allowed(a,b):
    s={re.sub(r'\[\d\]|_[pmlr]\b','',a),re.sub(r'\[\d\]|_[pmlr]\b','',b)}
    return s<= {'wr_rod','wr_ball7'} or s<={'wr_rod','wr_ball10'} or any(x.startswith(SOFT) for x in(a,b))
def check(p,d,y=0.,pairs=None,tol=.4):
    o=poses(p,d); Z=Rz(math.radians(y)); X={}
    for n,m in M.items():
        R,t=o[G[n]]
        if G[n]!='fix': R,t=Z@R,Z@t
        X[n]=tf(m,R,t)
    N=list(X); bb={n:np.array(X[n].bounding_box()) for n in N}; bad=[]
    for i,a in enumerate(N):
        for b in N[i+1:]:
            if G[a]==G[b] or allowed(a,b): continue
            if (bb[a][:3]>bb[b][3:]).any() or (bb[b][:3]>bb[a][3:]).any(): continue
            v=(X[a]^X[b]); vol=v.volume()
            if vol>tol: q=np.array(v.bounding_box()); bad.append((round(vol,2),a,b,q.round(1).tolist()))
    return sorted(bad,reverse=True)
if __name__=='__main__':
    print({g:[n for n in G if G[n]==g] for g in set(G.values())}) if 'v' in sys.argv else None
    W={}
    P=[(0,0),(60,0),(-60,0),(0,35),(0,-35),(20,35),(20,-35),(-20,35),(-20,-35),(40,18),(40,-18),(-40,18),(-40,-18)] if FAST else [(p,d) for p in range(-60,61,10) for d in range(-35,36,7) if abs(p)+1.2*abs(d)<=62]
    for p,d_ in P:
        for v,a,b,c in check(p,d_):
            k=(a,b); 
            if k not in W or W[k][0]<v: W[k]=(v,p,d_,c)
    print('pitch/side poses',len(P)); [print(' ',k,v) for k,v in sorted(W.items(),key=lambda x:-x[1][0])]
    W={}
    for y in range(-90,91,15):
        for p,d_ in ((0,0),(60,0),(-60,0),(20,35),(-20,-35)):
            for v,a,b,c in check(p,d_,y):
                if 'fix' not in (G[a],G[b]): continue
                k=(a,b)
                if k not in W or W[k][0]<v: W[k]=(v,y,p,d_,c)
    print('against the forearm over yaw'); [print(' ',k,v) for k,v in sorted(W.items(),key=lambda x:-x[1][0])]
