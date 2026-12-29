import pcbnew,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
b=pcbnew.LoadBoard(sys.argv[1]); cx,cy,w=map(float,sys.argv[2:5]); f,ax=plt.subplots(1,2,figsize=(20,10))
for s,A in enumerate(ax):
    la=[pcbnew.F_Cu,pcbnew.B_Cu][s]
    for q in b.GetPads():
        if not q.IsOnLayer(la): continue
        o=q.GetEffectivePolygon(la).Outline(0); P=[(o.CPoint(i).x/1e6-100,100-o.CPoint(i).y/1e6) for i in range(o.PointCount())]; m=P[0]
        if abs(m[0]-cx)>w or abs(m[1]-cy)>w: continue
        n=q.GetNetname(); c={'GND':'#999','VBUS':'#e88'}.get(n,'#8bd'); A.fill(*zip(*P),color=c); x=sum(p[0] for p in P)/len(P); y=sum(p[1] for p in P)/len(P); A.text(x,y,q.GetParentFootprint().GetReference()+'.'+q.GetNumber()+'\n'+n,fontsize=7,ha='center',va='center')
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T: p=t.GetPosition(); A.add_patch(plt.Circle((p.x/1e6-100,100-p.y/1e6),t.GetWidth(la)/2e6,color='k',alpha=.45))
        elif t.GetLayer()==la: p,q=t.GetStart(),t.GetEnd(); A.plot([p.x/1e6-100,q.x/1e6-100],[100-p.y/1e6,100-q.y/1e6],'g',lw=1)
    A.set_xlim(cx-w,cx+w); A.set_ylim(cy-w,cy+w); A.set_aspect('equal')
f.tight_layout(); f.savefig('zoom.png',dpi=60)
