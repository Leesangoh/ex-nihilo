"""Puts one more capacitor between a net and GND on a finished board: finds a free place next to a pad of the net, draws the short track, refills the ground areas."""
import pcbnew,sys,math
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
mm=pcbnew.ToMM; F=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(F(float(x)),F(float(y))); FPD='/usr/share/kicad/footprints/'
def poly(s):
    return unary_union([Polygon([(mm(s.COutline(i).CPoint(j).x),mm(s.COutline(i).CPoint(j).y)) for j in range(s.COutline(i).PointCount())]).buffer(0) for i in range(s.OutlineCount())]) if s.OutlineCount() else Polygon()
def polyh(s):
    return poly(s).difference(unary_union([Polygon([(mm(s.CHole(i,h).CPoint(j).x),mm(s.CHole(i,h).CPoint(j).y)) for j in range(s.CHole(i,h).PointCount())]).buffer(0) for i in range(s.OutlineCount()) for h in range(s.HoleCount(i))]))
def shape(it,lay):
    s=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(s,lay,0,F(.005),pcbnew.ERROR_OUTSIDE); return poly(s)
def add(path,net,val,fpid,near=6.,clr=.13,w=.15,place=False):
    b=pcbnew.LoadBoard(path); N=b.FindNet(net); G=b.FindNet('GND'); lib,nm=fpid.split(':'); refs={f.GetReference() for f in b.GetFootprints()}; ref=next(f'C{i}' for i in range(1,999) if f'C{i}' not in refs)
    best=None; tmp=[]
    for lay in (pcbnew.B_Cu,pcbnew.F_Cu):
        fr=pcbnew.B_CrtYd if lay==pcbnew.B_Cu else pcbnew.F_CrtYd
        other=[];own=[];gnd=[]
        for t in b.GetTracks():
            if t.IsOnLayer(lay): (own if t.GetNetname()==net else gnd if t.GetNetname()=='GND' else other).append(shape(t,lay))
            if t.Type()==pcbnew.PCB_VIA_T: gnd.append(shape(t,lay)) if t.GetNetname()=='GND' else None
        for p in b.GetPads():
            if p.IsOnLayer(lay): (own if p.GetNetname()==net else gnd if p.GetNetname()=='GND' else other).append(shape(p,lay))
        for z in b.Zones():
            if z.GetIsRuleArea() or not z.IsOnLayer(lay) or z.GetNetname()=='GND': continue
            other.append(poly(z.Outline()))
        for z in b.Zones():
            if z.GetIsRuleArea() and z.IsOnLayer(lay): other.append(poly(z.Outline()))
        court=[]
        for f in b.GetFootprints():
            if (f.GetLayer()==lay):
                c=poly(f.GetCourtyard(fr)); court.append(c if not c.is_empty else Polygon())
            else:
                for p in f.Pads():
                    if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH: court.append(shape(p,lay).buffer(.2))
        out=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(out); edge=polyh(out)
        O=unary_union(other).buffer(clr); K=unary_union(court); own=[x for x in own if not x.is_empty]
        for rot in (0,90,180,270):
            f=pcbnew.FootprintLoad(FPD+lib+'.pretty',nm); b.Add(f); tmp.append(f); f.SetPosition(V(0,0)); 
            if lay==pcbnew.B_Cu: f.SetLayerAndFlip(lay)
            f.SetOrientationDegrees(rot); f.BuildCourtyardCaches(); ct=poly(f.GetCourtyard(fr)); P={p.GetNumber():shape(p,lay) for p in f.Pads()}
            import shapely,numpy as np
            own_=[Point(q.representative_point()) for q in own]; pts=[]
            for q in own_:
                if all(q.distance(z)>.3 for z in pts): pts.append(q)
            if not pts: continue
            win=unary_union(pts).envelope.buffer(near+2); Ow=O.intersection(win); Kw=K.intersection(win); Ew=edge.buffer(-.45); Gw=unary_union(gnd).intersection(win); Sw=unary_union(own)
            x0,y0,x1,y1=unary_union(pts).bounds; X,Y=np.meshgrid(np.arange(x0-near,x1+near,.1),np.arange(y0-near,y1+near,.1)); X=X.ravel(); Y=Y.ravel(); B=lambda s:shapely.box(X+s.bounds[0],Y+s.bounds[1],X+s.bounds[2],Y+s.bounds[3])
            for g_ in (Ow,Kw,Ew,Gw,Sw): shapely.prepare(g_)
            c=B(ct); p1=B(P['1']); p2=B(P['2']); ok=shapely.contains(Ew,c)&~shapely.intersects(Kw,c); 
            ok&=(shapely.distance(Ow,p1)>(.2 if place else 0)); ok&=~shapely.intersects(Ow,p2); I=np.where(ok)[0]; I=I[(shapely.distance(p2[I],Sw)>=clr)&(shapely.distance(p1[I],Gw)>=clr)]
            if place:
                a=shapely.get_coordinates(shapely.centroid(p1[I]))
                for q in pts:
                    if len(I):
                        D=np.hypot(a[:,0]-q.x,a[:,1]-q.y); k=int(D.argmin()); m=I[k]
                        if best is None or D[k]<best[0]: best=(D[k],lay,rot,X[m],Y[m],[])
                continue
            for q in pts:
                a=shapely.get_coordinates(shapely.centroid(p1[I])); D=np.hypot(a[:,0]-q.x,a[:,1]-q.y)
                for k in np.argsort(D)[:150]:
                    if D[k]>near or (best and D[k]>best[0]): break
                    m=I[k]; ax,ay=a[k]
                    for path_ in ([(ax,ay),(q.x,q.y)],[(ax,ay),(ax,q.y),(q.x,q.y)],[(ax,ay),(q.x,ay),(q.x,q.y)]):
                        L=LineString(path_); l=L.buffer(w/2); s=L.length
                        if l.intersects(Ow) or l.distance(p2[m])<clr or l.distance(Gw)<clr: continue
                        if best is None or s<best[0]: best=(s,lay,rot,X[m],Y[m],path_)
    for f in tmp: b.Delete(f)
    if not best: print(path,'no place'); return None
    s,lay,rot,x,y,pa=best; f=pcbnew.FootprintLoad(FPD+lib+'.pretty',nm); b.Add(f); f.SetReference(ref); f.SetValue(val); f.SetPosition(V(0,0))
    if lay==pcbnew.B_Cu: f.SetLayerAndFlip(lay)
    f.SetOrientationDegrees(rot); f.SetPosition(V(x,y)); f.Reference().SetVisible(False); f.SetFPID(pcbnew.LIB_ID(lib,nm))
    for p in f.Pads(): p.SetNet(N if p.GetNumber()=='1' else G)
    for u,v in zip(pa,pa[1:]):
        if u==v: continue
        t=pcbnew.PCB_TRACK(b); t.SetStart(V(*u)); t.SetEnd(V(*v)); t.SetWidth(F(w)); t.SetLayer(lay); t.SetNet(N); b.Add(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(path); print(path,ref,b.GetLayerName(lay),round(x,2),round(y,2),rot,'track',round(s,2)); return ref
if __name__=='__main__': add(*sys.argv[1:5],near=float(sys.argv[5]) if len(sys.argv)>5 else 6.,place=len(sys.argv)>6)
