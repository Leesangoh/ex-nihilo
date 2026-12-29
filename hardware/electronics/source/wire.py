"""Joins one pad of a finished board to its net: shortest way on a fine grid over the signal layers, everything else stays as it is."""
import pcbnew,sys,heapq,numpy as np,shapely
from shapely.geometry import Point,box
from shapely.ops import unary_union
from addcap import shape,poly,polyh,mm,F,V
def wire(path,ref,pad,near=5.,g=.05,w=.1,clr=.1,via=.125,layers=None):
    b=pcbnew.LoadBoard(path); f=b.FindFootprintByReference(ref); p=[q for q in f.Pads() if q.GetNumber()==pad][0]; net=p.GetNetname(); c=p.GetPosition(); cx,cy=mm(c.x),mm(c.y); nl=b.GetCopperLayerCount(); L=layers or ([pcbnew.F_Cu]+[getattr(pcbnew,f'In{i}_Cu') for i in range(1,nl-1)]+[pcbnew.B_Cu]); win=box(cx-near,cy-near,cx+near,cy+near)
    X,Y=np.meshgrid(np.arange(cx-near,cx+near+g,g),np.arange(cy-near,cy+near+g,g)); P=shapely.points(X.ravel(),Y.ravel()); out=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(out); edge=polyh(out).buffer(-.2-w/2); shapely.prepare(edge); inside=shapely.contains(edge,P); inv=shapely.contains(polyh(out).buffer(-.2-via),P)
    free=[];own=[];Zc=[];vfree=inv.copy(); planes=[]
    for l in L:
        o=[];m=[]
        for t in b.GetTracks():
            if t.IsOnLayer(l) or t.Type()==pcbnew.PCB_VIA_T:
                s=shape(t,l) if t.IsOnLayer(l) else Point(mm(t.GetPosition().x),mm(t.GetPosition().y)).buffer(.13)
                if s.intersects(win): (m if t.GetNetname()==net else o).append(s)
        for q in b.GetPads():
            if q.IsOnLayer(l):
                s=shape(q,l)
                if s.intersects(win): (m if q.GetNetname()==net and not(q.GetParentFootprint().GetReference()==ref and q.GetNumber()==pad) else o if q.GetNetname()!=net else []).append(s)
            if q.GetDrillSize().x>0: s=Point(mm(q.GetPosition().x),mm(q.GetPosition().y)).buffer(mm(q.GetDrillSize().x)/2+.15); (o.append(s) if s.intersects(win) and q.GetNetname()!=net else None)
        plane=False; zz=[]
        for z in b.Zones():
            if not z.IsOnLayer(l): continue
            s=poly(z.Outline())
            if z.GetIsRuleArea():
                if z.GetDoNotAllowTracks() and s.intersects(win): o.append(s)
            elif z.GetNetname()==net and l not in(pcbnew.F_Cu,pcbnew.B_Cu): plane=True; m.append(s)
            elif z.GetNetname()!='GND' and l in(pcbnew.F_Cu,pcbnew.B_Cu) and s.intersects(win): zz.append(s)            # a filled area gives way to a track, at a price
            elif z.GetNetname()!='GND' and s.intersects(win) and l not in planes and not(nl==8 and l==pcbnew.In3_Cu): o.append(s)
            elif l not in(pcbnew.F_Cu,pcbnew.B_Cu) and s.intersects(win) and s.area>.3*poly(out).area and (nl<8 or l in(pcbnew.In1_Cu,pcbnew.In3_Cu)): planes.append(l)       # inner plane: no tracks in it
        O=unary_union(o); shapely.prepare(O); d=shapely.distance(P,O) if o else np.full(len(P),9.); free.append(inside&(d>=w/2+clr)&(l not in planes)); 
        Zc.append(np.where(shapely.contains(unary_union(zz),P),4.,1.).reshape(X.shape) if zz else np.ones(X.shape))
        M=unary_union(m) if m else None; own.append(shapely.contains(M,P) if M is not None else np.zeros(len(P),bool)); vfree&=(d>=via+clr) if not (l in planes) else True
        if l in planes:                                             # through a foreign plane a via is fine, the fill keeps away
            oo=[s for s in o if s.area<1.]; O2=unary_union(oo) if oo else None
            if O2 is not None: vfree&=shapely.distance(P,O2)>=via+clr
    n,mw=X.shape; free=[a.reshape(n,mw) for a in free]; own=[a.reshape(n,mw) for a in own]; vf=vfree.reshape(n,mw); s=(L.index(pcbnew.B_Cu if f.GetLayer()==pcbnew.B_Cu else pcbnew.F_Cu),int(round(near/g)),int(round(near/g)))
    D={s:0};prev={};h=[(0,s)];end=None; me=shapely.contains(shape(p,L[s[0]]),P).reshape(n,mw)
    while h:
        d,u=heapq.heappop(h)
        if d>D.get(u,1e9): continue
        l,i,j=u
        if own[l][i,j]: end=u; break
        for di,dj in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            a,c_=i+di,j+dj
            if 0<=a<n and 0<=c_<mw and (free[l][a,c_] or own[l][a,c_] or (l==s[0] and me[a,c_])):
                v=(l,a,c_); nd=d+g*(1.414 if di and dj else 1)*Zc[l][a,c_]
                if nd<D.get(v,1e9): D[v]=nd; prev[v]=u; heapq.heappush(h,(nd,v))
        if vf[i,j]:
            for k in range(len(L)):
                if k!=l and (free[k][i,j] or own[k][i,j]):
                    v=(k,i,j); nd=d+1.5
                    if nd<D.get(v,1e9): D[v]=nd; prev[v]=u; heapq.heappush(h,(nd,v))
    if end is None: print(path,ref,pad,net,'no way'); return False
    r=[end]
    while r[-1]!=s: r.append(prev[r[-1]])
    r.reverse(); N=b.FindNet(net); pt=lambda u:V(X[u[1],u[2]],Y[u[1],u[2]]); k=0
    while k<len(r)-1:
        a=r[k]; q=r[k+1]
        if q[0]!=a[0]: t=pcbnew.PCB_VIA(b); t.SetPosition(pt(a)); t.SetWidth(F(2*via)); t.SetDrill(F(.15)); t.SetNet(N); b.Add(t); k+=1; continue
        e=k+1; dr=(q[1]-a[1],q[2]-a[2])
        while e+1<len(r) and r[e+1][0]==a[0] and (r[e+1][1]-r[e][1],r[e+1][2]-r[e][2])==dr: e+=1
        t=pcbnew.PCB_TRACK(b); t.SetStart(pt(a)); t.SetEnd(pt(r[e])); t.SetWidth(F(w)); t.SetLayer(L[a[0]]); t.SetNet(N); b.Add(t); k=e
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(path); print(path,ref,pad,net,f'{D[end]:.1f} mm, vias',sum(r[i][0]!=r[i+1][0] for i in range(len(r)-1))); return True
if __name__=='__main__': wire(sys.argv[1],sys.argv[2],sys.argv[3],*map(float,sys.argv[4:]))
