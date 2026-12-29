import pcbnew,sys,collections
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
HV=lambda n:n in('VBUS','+48V','BATF','BATP','KEYED') or n.startswith(('PH_','SW_','B_','VI','SW12','SW24','SW18','PHASE'))
for n in sys.argv[1:]:
    b=pcbnew.LoadBoard(f'../boards/{n}.kicad_pcb'); res={}
    for lay in b.GetEnabledLayers().CuStack():
        G=[]
        def poly(ps,net):
            for i in range(ps.OutlineCount()):
                o=ps.Outline(i); P=[(o.CPoint(k).x/1e6,o.CPoint(k).y/1e6) for k in range(o.PointCount())]
                H=[[(ps.Hole(i,h).CPoint(k).x/1e6,ps.Hole(i,h).CPoint(k).y/1e6) for k in range(ps.Hole(i,h).PointCount())] for h in range(ps.HoleCount(i))]
                if len(P)>2: G.append((net,Polygon(P,H).buffer(0)))
        for t in b.GetTracks():
            if t.IsOnLayer(lay):
                ps=pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(ps,lay,0,5000,pcbnew.ERROR_INSIDE); poly(ps,t.GetNetname())
        for p in b.GetPads():
            if p.IsOnLayer(lay):
                ps=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps,lay,0,5000,pcbnew.ERROR_INSIDE); poly(ps,p.GetNetname())
        for z in b.Zones():
            if z.IsOnLayer(lay) and not z.GetIsRuleArea(): poly(z.GetFilledPolysList(lay),z.GetNetname())
        T=STRtree([g for _,g in G]); mn=[]
        for i,(a,g) in enumerate(G):
            if not HV(a): continue
            for j in T.query(g.buffer(.14)):
                c,h=G[j]
                if c==a or (HV(c) and j<i): continue
                d=g.distance(h)
                if d<(.129 if b.GetLayerName(lay) in('F.Cu','B.Cu') else .099): q=g.representative_point(); mn.append((round(d,3),a,c))
        cnt=collections.Counter((a,c) for d,a,c in mn); best={}
        for d,a,c in mn: best[a,c]=min(best.get((a,c),9),d)
        if mn: res[b.GetLayerName(lay)]=(len(mn),sorted(((v,)+k+(cnt[k],) for k,v in best.items()))[:7])
    print('==',n)
    for k,v in res.items(): print('  ',k,v)
