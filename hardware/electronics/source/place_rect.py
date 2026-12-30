import pcb; from pcb import *
class RLay(Lay):
    def __init__(s,d,out,holes=(),so=3.0,sd=2.2,edge=.35,gap=.2,step=.4,b_h=.95,hs=None):
        s.k='R'; s.blk=set(); s.d=d; s.holes=holes; s.sd=sd; s.so=so; s.step=step; s.bh=b_h
        s.fps={p['ref']:s.loadfp(p['fp']) for p in d.parts}; s.p={p['ref']:p for p in d.parts}; s.ex={r:ext(f) for r,f in s.fps.items()}; s.pads={r:{} for r in s.fps}
        for r,f in s.fps.items():
            for q in f.Pads():
                if q.GetNumber(): s.pads[r].setdefault(q.GetNumber(),[]).append((q.GetPosition().x/1e6,-q.GetPosition().y/1e6))
        s.o=out; sc=unary_union([Point(*p).buffer(so) for p in holes]) if holes else Polygon(); s.free=[out.buffer(-edge)-sc,out.buffer(-edge)-sc]; s.pos={}; s.occ=[[],[]]; s.gap=gap
    def loadfp(s,fp):
        n=fp.split(':')[1]
        if n=='PWR2': return simplefp(n,[(1,-2.6,0,4,4.4),(2,2.6,0,4,4.4)])
        if n=='PADS3': return simplefp(n,[(i+1,(i-1)*2.1,0,1.5,2.4) for i in range(3)])
        if n=='LUG': return simplefp(n,[(1,0,0,13,13)])
        if n=='FUSE881': return simplefp(n,[(1,-5.6,0,5.2,8.6),(2,5.6,0,5.2,8.6)])
        if n=='FUSE45': return simplefp(n,[(1,-4.4,0,3.,3.8),(2,4.4,0,3.,3.8)])      # PROSEMI DHC45, 11.2 x 5 x 5 mm. Final pads: limb_fuses.py
        if n=='FUSE456': return simplefp(n,[(1,-3.7,0,3.4,3.4),(2,3.7,0,3.4,3.4)])
        if n=='STUD': return simplefp(n,[(1,0,0,8,8)])
        return load('S',fp)
    def block(s):
        for r,(x,y,rot,side) in list(s.pos.items()):
            if r+'~' in s.blk: continue
            for q in s.fps[r].Pads():
                if q.GetAttribute() in(pcbnew.PAD_ATTRIB_PTH,pcbnew.PAD_ATTRIB_NPTH):
                    a,b_=q.GetPosition().x/1e6,-q.GetPosition().y/1e6; a=-a if side else a; c,z=math.cos(math.radians(rot)),math.sin(math.radians(rot)); s.occ[1-side].append((r+'~',Point(x+c*a-z*b_,y+z*a+c*b_).buffer(max(q.GetSize().x,q.GetSize().y)/2e6+.05)))
            s.blk.add(r+'~')
    def auto(s,refs,**k):
        s.block(); f=[]
        for r in refs: f+=super().auto([r],**k); s.block() if any(q.GetAttribute()==pcbnew.PAD_ATTRIB_PTH for q in s.fps[r].Pads()) else None
        return f
    def putc(s,r,x,y,rot=0,side=0):
        b=s.ex[r].bounds; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; cx=-cx if side else cx; a=math.radians(rot); s.put(r,0,0,rot=rot,side=side,xy=(x-(cx*math.cos(a)-cy*math.sin(a)),y-(cx*math.sin(a)+cy*math.cos(a))))
    def grid(s): 
        b=s.o.bounds; X,Y=np.meshgrid(np.arange(b[0]+.5,b[2],s.step),np.arange(b[1]+.5,b[3],s.step),indexing='ij'); return X.ravel(),Y.ravel()
    def owners(s,W={}):
        """passives belong to the last chip that was added before them"""
        o=None; near={}
        for q in s.d.parts:
            r=q['ref']
            if len(s.pads[r])>4 or (r[0] in 'UQ' and len(s.pads[r])>2): o=r; continue
            if o is None or o not in s.pos: continue
            T=[]; on=s.p[o]['nets']
            for n,net in q['nets'].items():
                c=[m for m,x in on.items() if x==net and m in s.pads[o]]
                if c and net: T.append((n,np.mean([min(s.padxy(o,m),key=lambda z:0) for m in c[:1]],0),{'GND':.3}.get(net,2.)))
            near[r]=T or (s.pos[o][:2],.5)
        return near
