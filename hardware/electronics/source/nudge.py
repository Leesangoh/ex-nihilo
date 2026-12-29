"""Moves track corners and vias by a few hundredths of a millimetre until every bare face keeps 0.13 mm between a 48 V net and any other net."""
import pcbnew,sys,math,os,collections,random
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
mm=1e6; F,B=pcbnew.F_Cu,pcbnew.B_Cu
HV=lambda n:n in('VBUS','BATF','BATP','KEYED') or n.startswith(('PH_','SW_','B_','VI','SW12','SW24','SW18'))
def need(a,c,l): 
    if a==c: return 0
    return .132 if l in(F,B) and (HV(a) or HV(c)) else .1
def run(n):
    b=pcbnew.LoadBoard(f'{SRC}/{n}.kicad_pcb'); cu=list(b.GetEnabledLayers().CuStack())
    fixed={l:[] for l in cu}
    for p in b.GetPads():
        for l in cu:
            if p.IsOnLayer(l) or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH:
                if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: q=p.GetPosition(); fixed[l].append(('#',Point(q.x/mm,q.y/mm).buffer(p.GetDrillSize().x/2e6+.1))); continue
                s=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s,l,0,2000,pcbnew.ERROR_INSIDE)
                for i in range(s.OutlineCount()): o=s.Outline(i); fixed[l].append((p.GetNetname(),Polygon([(o.CPoint(k).x/mm,o.CPoint(k).y/mm) for k in range(o.PointCount())])))
    for e in b.GetDrawings():
        if e.GetLayer()==pcbnew.Edge_Cuts:
            o=pcbnew.SHAPE_POLY_SET(); a,c=e.GetStart(),e.GetEnd(); g=LineString([(a.x/mm,a.y/mm),(c.x/mm,c.y/mm)]) if e.GetShape()==pcbnew.SHAPE_T_SEGMENT else LineString([((e.GetCenter().x+e.GetRadius()*math.cos(math.radians(e.GetArcAngleStart().AsDegrees()+e.GetArcAngle().AsDegrees()*k/12)))/mm,(e.GetCenter().y+e.GetRadius()*math.sin(math.radians(e.GetArcAngleStart().AsDegrees()+e.GetArcAngle().AsDegrees()*k/12)))/mm) for k in range(13)])
            [fixed[l].append(('#e',g)) for l in cu]
    FT={l:STRtree([g for _,g in fixed[l]]) for l in cu}
    # nodes: every end point of a track or via, shared by net and place
    T=[t for t in b.GetTracks()]; node={}; use=collections.defaultdict(list)
    def nd(net,p): return node.setdefault((net,p.x,p.y),[p.x/mm,p.y/mm])
    items=[]
    for t in T:
        net=t.GetNetname()
        if t.Type()==pcbnew.PCB_VIA_T: a=nd(net,t.GetPosition()); it=dict(k='v',net=net,n=(a,),w=t.GetWidth(F)/2e6 if hasattr(t,'GetWidth') else .175,L=cu,t=t)
        else: a=nd(net,t.GetStart()); c=nd(net,t.GetEnd()); it=dict(k='t',net=net,n=(a,c),w=t.GetWidth()/2e6,L=[t.GetLayer()],t=t)
        items.append(it); [use[id(q)].append(it) for q in it['n']]
    NN={id(v):v for v in node.values()}
    # nodes that sit in a pad must stay inside that pad: keep them fixed
    locked={}
    for (net,x,y),v in node.items():
        P=Point(v)
        for l in cu:
            for j in FT[l].query(P):
                if fixed[l][j][0]==net and fixed[l][j][1].distance(P)<1e-6: locked.setdefault(id(v),[]).append(fixed[l][j][1])
    geo=lambda it:(Point(it['n'][0]) if it['k']=='v' or it['n'][0]==it['n'][1] else LineString(it['n']))
    cell=collections.defaultdict(set); C=.5
    def keys(it):
        xs=[q[0] for q in it['n']]; ys=[q[1] for q in it['n']]; r=it['w']+.2
        return [(i,j) for i in range(int((min(xs)-r)//C),int((max(xs)+r)//C)+1) for j in range(int((min(ys)-r)//C),int((max(ys)+r)//C)+1)]
    for i,it in enumerate(items): it['i']=i; it['g']=geo(it); it['c']=keys(it); [cell[k].add(i) for k in it['c']]
    def cost(it):
        s=0
        for l in it['L']:
            for j in FT[l].query(it['g'].buffer(it['w']+.23)):
                net,g=fixed[l][j]; e=need(it['net'],net,l) if net[:1]!='#' else .1 if net=='#' else .202
                if e: d=it['g'].distance(g)-it['w']; s+=max(0,e-d-1e-4)
        S=set().union(*[cell[k] for k in it['c']])
        for j in S:
            o=items[j]
            if o is it: continue
            if it['k']=='v' and o['k']=='v' and it['n'][0] is not o['n'][0]: s+=4*max(0,.305-Point(it['n'][0]).distance(Point(o['n'][0])))
            if o['net']==it['net']: continue
            for l in it['L']:
                if l in o['L']: 
                    e=need(it['net'],o['net'],l); d=it['g'].distance(o['g'])-it['w']-o['w']; s+=max(0,e-d-1e-4)
        return s
    def upd(it): [cell[k].discard(it['i']) for k in it['c']]; it['g']=geo(it); it['c']=keys(it); [cell[k].add(it['i']) for k in it['c']]
    c0={it['i']:cost(it) for it in items}; print(n,'start',sum(v>1e-3 for v in c0.values()),round(sum(c0.values()),2),flush=True)
    rnd=random.Random(1)
    for sweep in range(20):
        bad=[it for it in items if cost(it)>1e-3]
        if not bad: break
        for it in bad:
            S=[it]+[items[j] for j in set().union(*[cell[k] for k in it['c']]) if items[j]['net']!=it['net'] and items[j]['g'].distance(it['g'])<it['w']+items[j]['w']+.14 and set(items[j]['L'])&set(it['L'])]
            for o in S:
                for v in o['n']:
                    U=use[id(v)]; base=sum(cost(u) for u in U); 
                    if base<1e-3: continue
                    old=tuple(v); best=(base-1e-3,None)
                    for r in((.015,.03,.06,.1) if SRC=='v2' else (.01,.025,.05,.09,.16,.25)):
                        for a in range(8 if SRC=='v2' else 12):
                            v[0]=old[0]+r*math.cos(a*2*math.pi/(8 if SRC=='v2' else 12)); v[1]=old[1]+r*math.sin(a*2*math.pi/(8 if SRC=='v2' else 12))
                            if id(v) in locked and not any(g.contains(Point(v)) for g in locked[id(v)]): continue
                            [upd(u) for u in U]; c=sum(cost(u) for u in U)
                            if c<best[0]: best=(c,tuple(v))
                    v[0],v[1]=best[1] or old; [upd(u) for u in U]
    c1=[(cost(it),it) for it in items]; bad=[(c,it) for c,it in c1 if c>1e-3]; print('   end',len(bad),round(sum(c for c,_ in bad),2),collections.Counter((it['k'],'in pad' if any(id(q) in locked for q in it['n']) else 'free') for _,it in bad),flush=True)
    V=lambda q:pcbnew.VECTOR2I(int(round(q[0]*mm)),int(round(q[1]*mm)))
    for it in items:
        if it['k']=='v': it['t'].SetPosition(V(it['n'][0]))
        else: it['t'].SetStart(V(it['n'][0])); it['t'].SetEnd(V(it['n'][1]))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f'v3/{n}.kicad_pcb')
SRC=os.environ.get('SRC','v2'); os.makedirs('v3',exist_ok=True)
for n in sys.argv[1:]: run(n)
