"""fk7: general forward kinematics from the assembly (all joints, followers too) + posed clash check. uses zero.json (all joints at 0)."""
import sys,re,json,os,numpy as np
sys.path.insert(0,'WORK/cadgen')
import fk as F, manifold3d as mf, trimesh
PR='WORK/cad-5931/project/'; asm=F.asm
FILE=dict(re.findall(r'use (\w+) = part\("([\w.]+)"',asm)); MIR=set(re.findall(r'use (\w+) = part\("[\w.]+", mirror: yz',asm))
MAT={b['id'].split('#')[-1]:np.array(b['matrix'],float).reshape(4,4).T for b in F.D['bodies']}
B={b[0]:b for b in F.bodies}
_fr={}
def frame(use,name):
    base=use.split('[')[0]; f=FILE[base]
    if f not in _fr:
        _fr[f]={n:(np.array(eval(o),float),np.array(eval(z),float)) for n,o,z in re.findall(r'frame (\w+) = place\(origin: (\[[^\]]*\]), z: (\[[^\]]*\])',open(PR+f+'.txt').read())}
    o,z=_fr[f][name]; M=MAT[use]
    if base in MIR and np.linalg.det(M[:3,:3])>0: o,z=o*[-1,1,1],z*[-1,1,1]
    return (M@np.r_[o,1])[:3]-[0,0,F.DROP], M[:3,:3]@z
JO={}  # child -> (joint name, kind, parent, origin, axis, follows, ratio)
for m in re.finditer(r'joint (\w+) = (\w+)\(([\w\[\]]+)\.(\w+), ([\w\[\]]+)\.(\w+)([^\n]*)',asm):
    n,k,a,fa,b,fb,rest=m.groups()
    if a=='floor': continue
    o,z=(frame(a,fa) if k=='revolute' else (None,None))
    fo=re.search(r'follows: (\w+), ratio: (-?[\d.]+)',rest); JO[b]=(n,k,a,o,z,fo and fo.group(1),fo and float(fo.group(2)))
CUSTOM={}   # joint name -> function(q) degrees, for linkages that are not linear
ROOTS={b for b in B if b not in JO}
def pose(q,extra=None):
    T={}
    def ang(n,fo,ra): 
        if n in CUSTOM: return CUSTOM[n](q)
        return q.get(fo,0)*ra if fo else q.get(n,0)
    def get(b):
        if b in T: return T[b]
        if b not in JO: T[b]=(np.eye(3),np.zeros(3)); return T[b]
        n,k,a,o,z,fo,ra=JO[b]; R,t=get(a)
        if k=='revolute':
            r=F.rot(z,ang(n,fo,ra)); R,t=R@r,t+R@(o-r@o)
        T[b]=(R,t); return T[b]
    for b in B: get(b)
    return T
_mm={}
def man(n):
    if n not in _mm:
        b=B[n]; m=trimesh.Trimesh(b[2],b[3],process=True); m.merge_vertices()
        x=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
        if x.volume()<0: x=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces[:,::-1],np.uint32)))
        if x.is_empty(): print('EMPTY',n,x.status())
        _mm[n]=x
    return _mm[n]
def names(rx): return [n for n in B if re.fullmatch(rx,n)]
SOFT=re.compile(r'knit|hip_seat|hip_fill|^neck|sole|web|pad|muscle')
def thick(v): return 0 if v.is_empty() else 2*v.volume()/max(v.surface_area(),1e-6)
def clash(A,Bx,poses,min_v=2,skip=(),quiet=False,ref='0'):
    """A,Bx regex of body names. skip: pairs of regex allowed (threads). returns {pair:{pose:(vol,thick,center)}}"""
    a_,b_=names(A),names(Bx); best={}
    for pn,q in poses.items():
        T=pose(q); P={n:man(n).transform(np.c_[T[n]]) for n in set(a_)|set(b_)}; bb={n:P[n].bounding_box() for n in P}
        for x in a_:
            for y in b_:
                if x==y or (x in b_ and y in a_ and x>y): continue
                if any((re.fullmatch(s,x) and re.fullmatch(t,y)) or (re.fullmatch(s,y) and re.fullmatch(t,x)) for s,t in skip): continue
                if any(bb[x][i]>bb[y][i+3]-.02 or bb[y][i]>bb[x][i+3]-.02 for i in range(3)): continue
                v=P[x]^P[y]; vol=v.volume()
                if vol>min_v: c=np.array(v.bounding_box()); best.setdefault((x,y),{})[pn]=(round(vol,1),round(thick(v),2),tuple(np.round((c[:3]+c[3:])/2,1).tolist()))
    if not quiet:
        for k,d in sorted(best.items(),key=lambda kv:-max(x[1] for x in kv[1].values())):
            w=max(d,key=lambda p:d[p][1]); print('soft' if any(SOFT.search(n) for n in k) else 'HARD',k,'worst at',w,d[w],f'{len(d)}/{len(poses)} poses')
        if not best: print('no clash')
    return best
