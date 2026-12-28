"""autopad: shape of a rubber stop that fills the room between a fixed and a moving part just past the joint limit"""
from gapfind import *
from shapely.geometry import box as BX, MultiPolygon
from shapely import affinity
CL=.6
OKN=lambda n:not HAND.match(n) and not SOFT.search(n) and not n.startswith('stop_')
def lkn(*l): return [n for n in B if LK[n] in l and OKN(n)]
_pc={}
def pol(n,axis,a,k):
    key=(n,axis,round(a,2))
    if key not in _pc:
        p=poly(B[n][2],B[n][3],axis,a,k); _pc[key]=p
    return _pc[key]
def pad(j,e,mv,fx,slab,region,pocket=None,host=None,step=1.2,cl=CL,sweep=8,mvskip='',fxskip='',minarea=8,q0=None):
    ax=F.J[j][1]; A=int(np.argmax(np.abs(ax))); s=np.sign(ax[A]); P=np.array(F.J[j][2],float); k=[i for i in range(3) if i!=A]; hand=-1 if A==1 else 1
    lo,hi=F.LIM[j]; L=[lo,hi][e]; angs=list(np.linspace(L+(cl if e else -cl),(lo+hi)/2,sweep))
    mu=[];fu=[]
    for a in np.arange(slab[0]+.3,slab[1],step):
        for n in mv:
            if mvskip and re.fullmatch(mvskip,n): continue
            p=pol(n,A,a,k)
            if p is None: continue
            for g in angs: mu.append(affinity.rotate(p,g*s*hand,origin=(P[k[0]],P[k[1]])))
        for n in fx:
            if fxskip and re.fullmatch(fxskip,n): continue
            p=pol(n,A,a,k)
            if p is None: continue
            if pocket is not None and n==host: p=p.difference(pocket)
            fu.append(p)
    M=unary_union([m.buffer(0) for m in mu]); X=unary_union([f.buffer(0) for f in fu]) if fu else Polygon()
    q=region.difference(M).difference(X.buffer(.03)); q=q.buffer(-.4).buffer(.4,join_style=2).simplify(.08)
    qs=[g for g in getattr(q,'geoms',[q]) if g.area>minarea]; return sorted(qs,key=lambda g:-g.area),M,X,(P[k[0]],P[k[1]])
def pts(g,d=2): return '['+', '.join(f'[{x:.{d}f}, {y:.{d}f}]' for x,y in list(g.exterior.coords)[:-1])+']'
