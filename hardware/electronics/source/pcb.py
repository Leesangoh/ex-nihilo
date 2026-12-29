import pcbnew,sys,json,os,math,numpy as np
from pcbnew import VECTOR2I
def mm(v): return int(round(float(v)*1e6))
from shapely.geometry import Point,Polygon,box,LineString
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from shapely.strtree import STRtree
from geo import *; from drive import drive
FP='/usr/share/kicad/footprints/'; OX,OY=100,100
def V2(x,y): return VECTOR2I(mm(OX+x),mm(OY-y))          # model axes: y up
def simplefp(name,pads,side='F'):
    f=pcbnew.FOOTPRINT(None); f.SetFPID(pcbnew.LIB_ID('exn',name)); f.SetAttributes(pcbnew.FP_SMD)
    for n,x,y,w,h in pads:
        p=pcbnew.PAD(f); p.SetNumber(str(n)); p.SetShape(pcbnew.PAD_SHAPE_RECT); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetSize(VECTOR2I(mm(w),mm(h))); p.SetPosition(VECTOR2I(mm(x),mm(y)))
        ls=pcbnew.LSET(); [ls.AddLayer(l) for l in(pcbnew.F_Cu,pcbnew.F_Mask)]; p.SetLayerSet(ls); f.Add(p)
    return f
PADDIM=dict(S=dict(POWER=(2.0,2.0),PHASE=(2.2,1.8)),XS=dict(POWER=(1.5,2.0),PHASE=(2.0,1.8)),M=dict(POWER=(3.0,3.2),PHASE=(3,3)),F=dict(POWER=(3.2,4),PHASE=(4,4)),L=dict(POWER=(7,6.0),PHASE=(4,2.6)))
def load(k,fp):
    l,n=fp.split(':')
    if l!='exn': return pcbnew.FootprintLoad(FP+l+'.pretty',n)
    if n in('POWER','PHASE'): w,h=PADDIM[k][n]; return simplefp(n,[(1,0,0,w,h)])
    if n=='FPC4' and k=='L': return pcbnew.FootprintLoad(FP+'Connector_JST.pretty','JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal')
    if n=='FPC4': return simplefp(n,[(i+1,(i-1.5)*.32,0,.18,2.0) for i in range(4)])
    if n=='PADS6': return simplefp(n,[(i+1,(i-2.5)*.5,0,.28,1.4) for i in range(6)])
    if n=='PADS4': return simplefp(n,[(i+1,(i-1.5)*.9,0,.6,1.2) for i in range(4)])
def ext(f):
    """outline of pads and body in footprint axes, y up"""
    P=[]
    for p in f.Pads():
        b=p.GetBoundingBox(); P.append((b.GetLeft(),b.GetTop(),b.GetRight(),b.GetBottom()))
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_Fab and g.GetClass()!='PCB_TEXT' and 'TEXT' not in g.GetClass().upper():
            b=g.GetBoundingBox(); P.append((b.GetLeft(),b.GetTop(),b.GetRight(),b.GetBottom()))
    a=np.array(P)/1e6; return box(a[:,0].min(),-a[:,3].max(),a[:,2].max(),-a[:,1].min())
class Lay:
    def __init__(s,k,edge=.25,gap=.13):
        s.k=k; s.d=drive(k); s.fps={p['ref']:load(k,p['fp']) for p in s.d.parts}; s.p={p['ref']:p for p in s.d.parts}; s.ex={r:ext(f) for r,f in s.fps.items()}
        s.pads={r:{} for r in s.fps}
        for r,f in s.fps.items():
            for q in f.Pads():
                if q.GetNumber(): s.pads[r].setdefault(q.GetNumber(),[]).append((q.GetPosition().x/1e6,-q.GetPosition().y/1e6))
        o=outline(k); s.o=o; so=RING[k]['so'] if k!='L' else 3; sc=unary_union([Point(*p).buffer(so) for p in screws(k)])
        s.free=[o.buffer(-edge)-sc,o.buffer(-edge)-sc]; s.pos={}; s.occ=[[],[]]; s.gap=gap
    def shape(s,r,x,y,rot,side): 
        e=s.ex[r]
        if side: e=Polygon([(-a,b) for a,b in e.exterior.coords])
        return translate(rotate(e,rot,origin=(0,0)),x,y)
    def put(s,r,rad,th,rot=None,side=0,force=False,xy=None):
        x,y=pol(rad,th) if xy is None else xy; rot=(th-90 if rot is None else rot); g=s.shape(r,x,y,rot,side)
        if not force:
            bad=[q for q,o in s.occ[side] if o.distance(g)<s.gap]; out=g.difference(s.free[side]).area
            if bad or out>.01: print(f'  !! {r} at {rad},{th}: hits {bad} outside {out:.2f}')
        s.pos[r]=(x,y,rot,side); s.occ[side].append((r,g))
        if s.p[r]['sym'].startswith('STM32'): s.free[1-side]=s.free[1-side]-g.buffer(-.15); s.free[side]=s.free[side]-g.buffer(.5)
        if s.p[r]['sym']=='EPC23102': s.free[1-side]=s.free[1-side]-unary_union([Point(*s.padxy(r,n)[0]).buffer(.33) for n in('1','2','4','6','12','11','13')]); s.free[1-side]=s.free[1-side]-translate(rotate((lambda q:q if not side else Polygon([(-a,b) for a,b in q.exterior.coords]) if q.geom_type=='Polygon' else unary_union([Polygon([(-a,b) for a,b in w.exterior.coords]) for w in q.geoms]))((lambda x:x)(box(-.95,-2.1,1.62,2.1)) if s.k in 'MF' else unary_union([box(-.75,-.5,1.62,.3),box(-.5,1.35,1.62,2.1),box(-.95,-2.1,1.62,-1.35)])),rot,origin=(0,0)),x,y)   # room for the vias of the switching node
    def padxy(s,r,n):
        x,y,rot,side=s.pos[r]; c,q=np.cos(np.radians(rot)),np.sin(np.radians(rot)); return [(x+c*(-a if side else a)-q*b,y+q*(-a if side else a)+c*b) for a,b in s.pads[r][n]]
    def auto(s,refs,sides=(1,0),W=None,near=None,lim=None):
        W=W or {}; k=s.k; R=RING.get(k); nets=s.d.nets(); fails=[]
        rr=np.arange(0,1) if k=='R' else np.arange(R['ri']+.4,R['ro'],.22) if R else np.arange(9,53,.45); da=np.degrees(.3/max(rr.mean(),.1))
        for r in refs:
            if r in s.pos: continue
            T=[]
            for n,net in s.p[r]['nets'].items():
                if net is None: continue
                w=W.get(net,{'GND':0,'VBUS':.0,'+3V3':.12,'+5V':.3,'VDRV':.3,'+3V3A':.4}.get(net,1.))
                c=[(q,m) for q,m in nets[net] if q!=r and q in s.pos]
                if w and c: T.append((n,w,np.array([xy for q,m in c for xy in s.padxy(q,m)])))
            if near and r in near and isinstance(near[r],list): T+=[(pn,w,np.array([xy])) for pn,xy,w in near[r]]
            elif near and r in near: T.append((None,near[r][1] if len(near[r])>1 else 1.,np.array([near[r][0]])))
            if k=='R': XX,YY=s.grid(); A=np.full(len(XX),90.)
            else: A,RR=np.meshgrid(np.arange(0,360,da),rr,indexing='ij'); A=A.ravel(); RR=RR.ravel(); XX=RR*np.cos(np.radians(A)); YY=RR*np.sin(np.radians(A))
            cand=[]
            for side in sides:
                if s.p[r]['h'] and side==1 and s.p[r]['h']>getattr(s,'bh',.95): continue
                for rel in(0,90,180,270):
                    rot=A-90+rel; c,q=np.cos(np.radians(rot)),np.sin(np.radians(rot)); cost=np.full(len(A),.15*(side==0))
                    for n,w,tg in T:
                        if n is None: px,py=XX,YY
                        else:
                            u,v=s.pads[r][n][0]; u=-u if side else u; px,py=XX+c*u-q*v,YY+q*u+c*v
                        cost=cost+w*np.min(np.hypot(px[:,None]-tg[None,:,0],py[:,None]-tg[None,:,1]),1)
                    cand.append(np.c_[cost,XX,YY,rot,np.full(len(A),side)])
            best=None
            if cand:
                C=np.vstack(cand); C=C[np.argsort(C[:,0],kind='stable')]; trees={sd:(STRtree([o for _,o in s.occ[sd]]) if s.occ[sd] else None) for sd in(0,1)}
                import shapely; [shapely.prepare(f) for f in s.free]
                e=s.ex[r]; rad_=min(e.bounds[2]-e.bounds[0],e.bounds[3]-e.bounds[1])/2
                # quick test: the middle of the part must be free
                for i0 in range(0,len(C),4000):
                    B=C[i0:i0+4000]; ok=np.zeros(len(B),bool)
                    for sd in(0,1):
                        mk=B[:,4]==sd
                        if not mk.any(): continue
                        pts=shapely.points(B[mk,1],B[mk,2]); o=shapely.contains(s.free[sd],pts)
                        if trees[sd] is not None:
                            hit=trees[sd].query(pts,predicate='dwithin',distance=rad_*.95+s.gap)[0]; o[np.unique(hit)]=False
                        ok[mk]=o
                    for cs,x,y,rot,sd in B[ok]:
                        sd=int(sd); g=s.shape(r,x,y,rot,sd)
                        if not s.free[sd].contains(g): continue
                        if trees[sd] is not None and len(trees[sd].query(g,predicate='dwithin',distance=s.gap)): continue
                        best=(cs,x,y,rot,sd); break
                    if best: break
            if best is None: fails.append(r); continue
            s.pos[r]=best[1:]; s.occ[best[4]].append((r,s.shape(r,*best[1:])))
        if fails: print('  no room for',fails)
        return fails
    def picture(s,fn):
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        f,ax=plt.subplots(1,2,figsize=(22,11))
        for side in(0,1):
            A=ax[side]; A.fill(*s.o.exterior.xy,color='#dfeee2'); [A.fill(*i.xy,color='w') for i in s.o.interiors]
            for p in (s.holes if s.k=='R' else screws(s.k)): A.add_patch(plt.Circle(p,s.so if s.k=='R' else RING[s.k]['so'] if s.k!='L' else 3,color='#ccc'))
            for r,g in s.occ[side]: A.plot(*g.exterior.xy,lw=.8,color='k'); A.text(g.centroid.x,g.centroid.y,r,fontsize=6,ha='center',va='center')
            A.set_aspect('equal'); A.set_title(['top','bottom, seen through'][side])
        f.tight_layout(); f.savefig(fn,dpi=70)
def fill(L,extra=(),first=(),sides_small=(1,0)):
    """everything that is not placed by hand: close to the pins it belongs to"""
    P=L.d.parts; near={}; order=list(first); k=L.k
    for p in 'ABC':
        g=[q for q in P if q['group']==f'7 Phase {p}']; st=None; cnt={}
        for q in g:
            r=q['ref']
            if r.startswith('U'+p): st=r; vin=L.padxy(r,'10')[0]; gn=L.padxy(r,'8')[0]; sw=L.padxy(r,'9')[-1]; e=(np.array(vin)-gn); ax=np.array([e[1],-e[0]])/np.hypot(*e); ax=ax*np.sign(ax@(np.array(L.padxy(r,'8')[0])-np.array(L.padxy(r,'7')[0]))); hf=[2.25,3.4]; continue
            n=set(q['nets'].values())
            if q['val']=='100n 100V': s0=hf.pop(0)*ax; near[r]=[('1',np.array(vin)+s0,4.),('2',np.array(gn)+s0,4.)]; order.append(r)
            elif q['val']=='2.2u' and 'VDRV' in n: near[r]=(L.padxy(st,'5')[0],2.); order.append(r)
            elif r[0]=='R' and any(x and x[:3]=='RB_' for x in n): order.insert(0,r)
            elif r[0] in 'CR' and r not in L.pos: order.append(r)
        ui=f'UI{p}'; 
        for q in g[-4:]:
            if q['val']=='100n' and ui in L.pos: near[q['ref']]=(L.padxy(ui,'6')[0],1.)
    def nr(ref,pin,w=1.): return (L.padxy(ref,pin)[0],w)
    rest=[q['ref'] for q in P if q['ref'] not in order and q['ref'] not in L.pos]
    bulk=[q['ref'] for q in P if q['group'].startswith('8') and q['ref'][0]=='C']
    return order,near,rest,bulk
def common_near(L,near):
    P=L.padxy; b={}
    for q in L.d.parts:
        r=q['ref']; g=q['group'][0]; n=set(q['nets'].values())
        if r in L.pos or r in near: continue
        if g=='1' and 'VBUS' in n and r[0]=='C': b[r]=(P('U2','2')[0],3.)
        elif g=='1' and n=={'+5V','GND'} and q['val']=='4.7u 10V': b[r]=(P('L1','2')[0],2.)
        elif g=='1' and n=={'+5V','GND'}: b[r]=(P('U3','1')[0],2.)
        elif g=='1' and '+3V3' in n: b[r]=(P('U3','6')[0],2.)
        elif g=='4' and r[0]=='C': b[r]=(P('U6','5' if '+3V3' in n else '3')[0],2.)
        elif r=='R17' or q['dnp']: b[r]=(P('U6','7')[0],1.)
    u=[c['ref'] for c in L.d.parts if c['group'][0]=='3' and c['ref'][0]=='C' and set(c['nets'].values())=={'+3V3','GND'}]
    for r,pin in zip(u,('A7','G1','B7')): b[r]=(P('U1',pin)[0],2.)
    u=[c['ref'] for c in L.d.parts if c['group'][0]=='3' and c['ref'][0]=='C' and set(c['nets'].values())=={'+3V3A','GND'}]
    for r in u: b[r]=(P('U1','G3')[0],2.)
    b.update(near); return b
L_NET={'POWER':['VBUS'],}
def build(L,fn,layers=8,thick=1.4,rules=None,ncpar=None):
    k=L.k; HO=L.holes if k=='R' else screws(k); hd=L.sd if k=='R' else (RING[k]['sd'] if k!='L' else 2.7); hs=L.so if k=='R' else (RING[k]['so'] if k!='L' else 3); b=pcbnew.NewBoard(fn); b.SetCopperLayerCount(layers); ds=b.GetDesignSettings(); ds.SetBoardThickness(mm(thick))
    ds.m_TrackMinWidth=mm(.09); ds.m_ViasMinSize=mm(.25); ds.m_MinThroughDrill=mm(.15); ds.m_ViasMinAnnularWidth=mm(.05); ds.m_CopperEdgeClearance=mm(.2); ds.m_HoleClearance=mm(.12); ds.m_HoleToHoleMin=mm(.15); ds.m_MinClearance=mm(.09); ds.m_SolderMaskMinWidth=0; ds.m_SolderMaskExpansion=mm(.03)
    nc=ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(mm(.1)); nc.SetTrackWidth(mm(.12)); nc.SetViaDiameter(mm(.35)); nc.SetViaDrill(mm(.15))
    N={}
    for n in L.d.nets(): ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); N[n]=ni
    b.nn=N
    def edge(pl):
        for ring in [pl.exterior]+list(pl.interiors):
            c=list(ring.coords)
            for p,q in zip(c[:-1],c[1:]):
                s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(.05)); s.SetStart(V2(*p)); s.SetEnd(V2(*q)); b.Add(s)
    edge(L.o)
    for i,p in enumerate(HO):
        f=pcbnew.FOOTPRINT(b); f.SetReference(f'H{i+1}'); f.Reference().SetVisible(False); f.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_BOARD_ONLY); q=pcbnew.PAD(f); q.SetShape(pcbnew.PAD_SHAPE_CIRCLE); q.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); sd=hd
        q.SetSize(VECTOR2I(mm(sd),mm(sd))); q.SetDrillSize(VECTOR2I(mm(sd),mm(sd))); q.SetLayerSet(q.UnplatedHoleMask()); q.SetLocalClearance(mm(hs-sd/2-.1)); f.Add(q); f.SetPosition(V2(*p)); b.Add(f)
    for r,f in L.fps.items():
        x,y,rot,side=L.pos[r]; f=L.fps[r]; f.SetReference(r); f.SetValue(L.p[r]['val']); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f); f.SetPosition(V2(x,y))
        if side: f.Flip(V2(x,y),pcbnew.FLIP_DIRECTION_LEFT_RIGHT); rot=rot+180
        f.SetOrientationDegrees(float(rot))
        for g in (list(f.GraphicalItems()) if k!='R' else ()):
            if g.GetLayer() in(pcbnew.F_SilkS,pcbnew.B_SilkS): f.Remove(g)
        for q in f.Pads():
            n=L.p[r]['nets'].get(q.GetNumber())
            if n: q.SetNet(N[n])
    b.BuildConnectivity(); return b
def check_pos(L,b):
    w=0
    for r in L.fps:
        f=b.FindFootprintByReference(r)
        for q in f.Pads():
            if q.GetNumber():
                c=q.GetPosition(); e=min(math.hypot(c.x/1e6-OX-x,OY-c.y/1e6-y) for x,y in L.padxy(r,q.GetNumber())); w=max(w,e)
    print('largest pad position error',round(w,4))
def via(b,n,x,y,d=.35,h=.15):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V2(x,y)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(b.nn[n]); b.Add(v); return v
def zone(b,n,layers,poly,prio=0,clear=.12,solid=True,minw=.12):
    z=pcbnew.ZONE(b); ls=pcbnew.LSET(); [ls.AddLayer(l) for l in layers]; z.SetLayerSet(ls); z.SetNet(b.nn[n]); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clear)); z.SetMinThickness(mm(minw)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); z.SetThermalReliefGap(mm(.12)); z.SetThermalReliefSpokeWidth(mm(.2))
    o=z.Outline(); o.NewOutline(); [o.Append(V2(*p)) for p in list(poly.exterior.coords)[:-1]]
    for h in poly.interiors: o.NewHole(); [o.Append(V2(*p),-1,o.HoleCount(0)-1) for p in list(h.coords)[:-1]]
    b.Add(z); return z
def copper(L,b,gnd=(1,),vb=(3,),sw=(5,),sig=(2,4,5,6)):
    """power copper: vias in the pads of the power parts, planes, phase areas"""
    CS,OS=(pcbnew.B_Cu,pcbnew.F_Cu) if L.pos['UA1'][3] else (pcbnew.F_Cu,pcbnew.B_Cu)
    k=L.k; In=[pcbnew.F_Cu]+[getattr(pcbnew,f'In{i}_Cu') for i in range(1,b.GetCopperLayerCount()-1)]+[pcbnew.B_Cu]
    pads=[]                                         # (net,polygon,sides)
    for f in b.GetFootprints():
        for q in f.Pads():
            bb=q.GetEffectivePolygon(pcbnew.F_Cu if q.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu) if q.GetAttribute()==pcbnew.PAD_ATTRIB_SMD else None
            if bb is None or not q.IsOnCopperLayer(): continue
            o=bb.Outline(0); pg=Polygon([(o.CPoint(i).x/1e6-OX,OY-o.CPoint(i).y/1e6) for i in range(o.PointCount())]); pads.append((q.GetNetname(),pg,q,f.GetReference()))
    vias=[]; hole=[Point(*p).buffer((RING[k]['sd'] if k!='L' else 2.7)/2) for p in screws(k)]; inner=L.o.buffer(-.36)
    def ok(n,x,y,d=.35):
        p=Point(x,y)
        if not inner.contains(p): return False
        if any(h.distance(p)<d/2+.3 for h in hole): return False
        for m,pg,_,_ in pads:
            if m!=n and pg.distance(p)<d/2+.105: return False
        return all((math.hypot(x-a,y-c)>=(d+e)/2+(.105 if m!=n else -d+.31)) for m,a,c,e in vias)
    def fillpad(n,pg,q,step=.5,mx=99,d=.35):
        c=pg.centroid; a=math.radians(q.GetOrientationDegrees()); u=(math.cos(a),math.sin(a)); w=(-u[1],u[0]); R=8; pts=[]
        for off in((0,0),(.5,.5)):
            z=[]
            for i in range(-R,R+1):
                for j in range(-R,R+1):
                    x=c.x+((i+off[0])*u[0]+(j+off[1])*w[0])*step; y=c.y+((i+off[0])*u[1]+(j+off[1])*w[1])*step
                    if pg.buffer(-.08).contains(Point(x,y)) and ok(n,x,y,d): z.append((math.hypot(x-c.x,y-c.y),x,y))
            if len(z)>len(pts): pts=z
        c0=0
        for _,x,y in sorted(pts):
            if c0<mx and ok(n,x,y,d): via(b,n,x,y,d,.15); vias.append((n,x,y,d)); c0+=1
        return c0
    cnt={}
    for n,pg,q,r in pads:                           # inner balls of the controller leave through a via in the ball
        if r=='U1' and n and q.GetNumber()[0] in 'BCDEF' and q.GetNumber()[1:] in('2','3','4','5','6'): c=pg.centroid; via(b,n,c.x,c.y,.25,.15); vias.append((n,c.x,c.y,.25))
    big=[p for p in pads if p[0] in('VBUS','GND') or p[0][:3] in('SW_','PH_')]; big.sort(key=lambda p:(p[0][:3]!='SW_',-p[1].area))
    def row(r,num,yy,xs):                           # one row of vias per power pad leaves lanes for the signals on the inner layers
        x,y,rot,side=L.pos[r]; n=L.p[r]['nets'][num]; c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot)); k0=0
        for u in xs:
            for dv in(0,.06,-.06,.12,-.12,.2,-.2,.3,-.3,.4,-.4,.5,-.5):
                v=yy+dv; uu=-u if side else u; X,Y=x+c*uu-s*v,y+s*uu+c*v
                if ok(n,X,Y,.35): via(b,n,X,Y,.35,.15); vias.append((n,X,Y,.35)); k0+=1; break
        cnt[r,num]=k0
    for r in L.p:
        if L.p[r]['sym']=='EPC23102': row(r,'9',-.1,np.arange(-.55,2.71,.4)); row(r,'10',1.72,np.arange(-.3,2.61,.45)); row(r,'8',-1.7,np.arange(-.75,2.61,.45))
    if k!='L':
        for r in('J1','J2'):                         # wires land here: vias only near the outer edge
            row(r,'1',-.55,(-.6,-.2,.2,.6)); a=cnt[r,'1']; row(r,'1',-.2,(-.6,-.2,.2,.6)); cnt[r,'1']+=a
    for n,pg,q,r in big:
        if (r,q.GetNumber()) in cnt or L.p[r]['sym']=='EPC23102' and pg.area>1: continue
        if pg.area>1.2: cnt[r,q.GetNumber()]=fillpad(n,pg,q,.6 if pg.area>3.5 else .5,99 if pg.area>3.5 else 2)
    for n,pg,q,r in big:
        if .12<pg.area<=1.2 and n in('GND','VBUS') and not r.startswith('J5'): cnt[r,q.GetNumber()]=fillpad(n,pg,q,.2,2 if pg.area>.5 else 1,.3)
    o=L.o.buffer(-.2)
    for i in gnd: zone(b,'GND',[In[i]],o,0,.12)
    for i in vb: zone(b,'VBUS',[In[i]],o,0,.12)
    zone(b,'GND',[pcbnew.F_Cu,pcbnew.B_Cu]+[In[i] for i in sig],o,0,.12,solid=False)
    for p in 'ABC':
        S=[pg for n,pg,_,_ in pads if n=='SW_'+p and pg.area>.5]; H=[pg for n,pg,_,_ in pads if n=='PH_'+p and pg.area>.5]
        a=unary_union(S).convex_hull.buffer(.15)&o; c=unary_union(H).convex_hull.buffer(.15)&o
        for g,n,ly,pr in((a,'SW_'+p,[OS]+[In[i] for i in sw],5),(c,'PH_'+p,[OS]+[In[i] for i in sw],6)):
            for q in(g.geoms if g.geom_type=='MultiPolygon' else [g]): zone(b,n,ly,q,pr,.13)
        zone(b,'SW_'+p,[CS],(unary_union([pg for n,pg,q,r in pads if n=='SW_'+p and r.startswith('U'+p) and pg.area>.5]).convex_hull)&o,5,.13)
        # VBUS on the top between the power pads of one phase
        V=[pg for n,pg,q,r in pads if n=='VBUS' and r.startswith('U'+p)]
        if len(V)>1:
            for pg in V: zone(b,'VBUS',[CS],pg.buffer(.35,join_style=2)&o,4,.13)
    return cnt
def planes(L,b,gnd,pw,small=('GND',),areas=(),vd=.45,vh=.2,step=.8,big=1.5):
    """rectangular boards: planes, power areas, vias in the pads of power nets"""
    In=[pcbnew.F_Cu]+[getattr(pcbnew,f'In{i}_Cu') for i in range(1,b.GetCopperLayerCount()-1)]+[pcbnew.B_Cu]; pads=[]
    for f in b.GetFootprints():
        for q in f.Pads():
            if not q.IsOnCopperLayer(): continue
            o=q.GetEffectivePolygon(pcbnew.F_Cu if q.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu).Outline(0); pads.append((q.GetNetname(),Polygon([(o.CPoint(i).x/1e6-OX,OY-o.CPoint(i).y/1e6) for i in range(o.PointCount())]),q,f.GetReference()))
    vias=[]; inner=L.o.buffer(-.5); hs=[Point(*h).buffer(L.so) for h in L.holes]; P=STRtree([p[1] for p in pads])
    def ok(n,x,y,d):
        p=Point(x,y)
        if not inner.contains(p) or any(h.distance(p)<d/2+.1 for h in hs): return False
        if any(pads[i][0]!=n for i in P.query(p,predicate='dwithin',distance=d/2+.13)): return False
        return all(math.hypot(x-a,y-c)>=((d+e)/2+.13 if m!=n else (vh+.2)) for m,a,c,e in vias if abs(x-a)<1 and abs(y-c)<1)
    for n,pg,q,r in pads:
        if r=='U1' and L.p[r]['sym'].endswith('CBYx') and n and q.GetNumber()[0] in 'BCDEF' and q.GetNumber()[1:] in('2','3','4','5','6'): c=pg.centroid; via(b,n,c.x,c.y,.25,.15); vias.append((n,c.x,c.y,.25))
    pn=set(gnd)|set(pw)|set(a[0] for a in areas)
    for n,pg,q,r in sorted(pads,key=lambda p:-p[1].area):
        if n not in pn or q.GetAttribute()==pcbnew.PAD_ATTRIB_PTH: continue
        c=pg.centroid; a=math.radians(q.GetOrientationDegrees()); u=(math.cos(a),math.sin(a)); w=(-u[1],u[0]); st,mx=(step*(1.5 if pg.area>30 else 1),60) if pg.area>big else (.25,2 if pg.area>.6 else 1); d,h=(vd,vh) if pg.area>big else (.3,.15); z=[]
        for i in range(-14,15):
            for j in range(-14,15):
                x=c.x+(i*u[0]+j*w[0])*st; y=c.y+(i*u[1]+j*w[1])*st
                if pg.buffer(-.05).contains(Point(x,y)): z.append((math.hypot(x-c.x,y-c.y),x,y))
        k=0
        for _,x,y in sorted(z):
            if k<mx and ok(n,x,y,d): via(b,n,x,y,d,h); vias.append((n,x,y,d)); k+=1
    o=L.o.buffer(-.3)
    for n,ls in list(gnd.items())+list(pw.items()): zone(b,n,[In[i] for i in ls],o,0,.15,solid=n not in small)
    for n,ls,pg,pr in areas: zone(b,n,[In[i] for i in ls],pg&o,pr,.2)
def power_layers(b,ids):
    for i in ids: b.SetLayerType(getattr(pcbnew,f'In{i}_Cu'),pcbnew.LT_POWER)
def fillz(b):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
