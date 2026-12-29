import pcbnew,subprocess,sys,math,re,shutil
OX=OY=100
def mm(v): return int(round(v*1e6))
SIG=dict(); CLS=dict(Default=(.1,.1),Rail=(.2,.1),High=(.2,.1),Gate=(.12,.1),Fine=(.1,.1))
import os
PAT=[('Rail',r'\+5V|'+('' if os.environ.get('THIN3') else r'\+3V3|')+('' if os.environ.get('THIN') else 'VDRV|')+r'VDRV_1|BUCK_ESR'),('High',r'VBUS|\+18V|[ABCD]\d_[UVW]|SW_.|PH_.|BUCK_SW'),('Gate',r'\+3V3|VDRV|VDD_.*|RDRV_.*|VPH_.*|VB_.*|RB_.*|\+3V3A')]
def _in(p,z):
    x=sum(q[0] for q in p)/len(p); y=sum(q[1] for q in p)/len(p); c=False; j=len(z)-1
    for i in range(len(z)):
        if (z[i][1]>y)!=(z[j][1]>y) and x<(z[j][0]-z[i][0])*(y-z[i][1])/(z[j][1]-z[i][1])+z[i][0]: c=not c
        j=i
    return c
def run(src,dst,only=None,use=None,layers=(0,2,4,5,6,7),planes=('GND','VBUS'),g=.05,it=60,kelvin=None,zonecost=5,via=(.25,.15)):
    b=pcbnew.LoadBoard(src); nl=b.GetCopperLayerCount(); rect='drive_' not in src or 'hand' in src or 'drive_W' in src; L=[pcbnew.F_Cu]+[getattr(pcbnew,f'In{i}_Cu') for i in range(1,nl-1)]+[pcbnew.B_Cu]; S=[L[i] for i in layers]
    nets=sorted({p.GetNetname() for p in b.GetPads() if p.GetNetname()}); ni={n:i for i,n in enumerate(nets)}; ck=list(CLS)
    cls=lambda n: next((c for c,r in PAT if re.fullmatch(r,n)),'Default'); shapes=[]; terms=[]; heads=[]
    xy=lambda p:(p.x/1e6-OX,OY-p.y/1e6)
    vias=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
    for v in vias: x,y=xy(v.GetPosition()); shapes.append((0,ni[v.GetNetname()],0,len(S)-1,v.GetWidth(pcbnew.F_Cu)/2e6,[(x,y)]))
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_TRACE_T and t.GetLayer() in S: shapes.append((0,ni[t.GetNetname()],S.index(t.GetLayer()),S.index(t.GetLayer()),t.GetWidth()/2e6,[xy(t.GetStart()),xy(t.GetEnd())]))
    zones=[z for z in b.Zones() if z.GetAssignedPriority()>0]; zl=[]
    for z in zones:
        o=z.Outline().Outline(0); pts=[xy(o.CPoint(i)) for i in range(o.PointCount())]
        for l in z.GetLayerSet().CuStack():
            if l in S: zl.append((ni[z.GetNetname()],S.index(l),zonecost,pts))
    for f in b.GetFootprints():
        for q in f.Pads():
            if q.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH: x,y=xy(q.GetPosition()); shapes.append((2,-1,0,0,q.GetDrillSize().x/2e6,[(x,y)])); rh=q.GetDrillSize().x/2e6+q.GetLocalClearance()/1e6; heads.append((x,y,rh)); shapes+=[(0,-5,0,0,rh-.1,[(x,y)]),(0,-5,len(S)-1,len(S)-1,rh-.1,[(x,y)])]; q.SetLocalClearance(mm(.2)); continue
            if not q.IsOnCopperLayer(): continue
            la=pcbnew.F_Cu if q.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu; o=q.GetEffectivePolygon(la).Outline(0); pts=[xy(o.CPoint(i)) for i in range(o.PointCount())]; n=q.GetNetname(); li=S.index(la); l0,l1=(0,len(S)-1) if q.GetAttribute()==pcbnew.PAD_ATTRIB_PTH else (li,li)
            shapes.append((0,ni[n] if n else -1-len(shapes)%30000-2,l0,l1,0,pts))
            if n:
                has=any(v.GetNetname()==n and q.HitTest(v.GetPosition()) for v in vias)
                if n in planes and has: continue
                if rect and n in planes and any(zn==ni[n] and zl_ in range(l0,l1+1) and _in(pts,zp) for zn,zl_,_,zp in zl): continue
                if not rect and n[:3] in('SW_','PH_') and q.GetSize().x*q.GetSize().y>.9e12 and not f.GetReference().startswith('RS'): continue      # joined by copper areas
                terms.append((ni[n],l0,l1,pts))
    e=[s for s in b.GetDrawings() if s.GetLayer()==pcbnew.Edge_Cuts]; bb=b.GetBoardEdgesBoundingBox(); x0,y1=xy(bb.GetOrigin()); x1,y0=xy(bb.GetEnd()); x0-=.5;y0-=.5;x1+=.5;y1+=.5
    for s in e: shapes.append((1,-1,0,0,0,[xy(s.GetStart()),xy(s.GetEnd())]))
    x0=math.floor(x0/g)*g; y0=math.floor(y0/g)*g
    with open('r.in','w') as f:
        f.write(f'{int((x1-x0)/g)+1} {int((y1-y0)/g)+1} {len(S)} {g} {x0} {y0} {len(ck)} {via[0]/2} .1 1.2\n'+''.join(f'{CLS[c][0]/2} {CLS[c][1]}\n' for c in ck)+f'{len(nets)}\n'+''.join(f'{ck.index(cls(n))} {int(n in planes)}\n' for n in nets)+f'{len(shapes)}\n')
        for k,n,a,c,r,p in shapes: f.write(f'{k} {n} {a} {c} {r} {len(p)} '+' '.join(f'{x:.5f} {y:.5f}' for x,y in p)+'\n')
        f.write(f'{len(terms)}\n'); [f.write(f'{n} {a} {c} {len(p)} '+' '.join(f'{x:.5f} {y:.5f}' for x,y in p)+'\n') for n,a,c,p in terms]
        f.write(f'{len(zl)}\n'); [f.write(f'{n} {a} {a} {c} {len(p)} '+' '.join(f'{x:.5f} {y:.5f}' for x,y in p)+'\n') for n,a,c,p in zl]
    if only: shutil.copy('r.in',only); return
    if not use: subprocess.run(f'./router r.in r.out {it} 2>r.log',shell=True)
    else: shutil.copy(use,'r.out')
    bad=[]
    lines=[l.split() for l in open('r.out')]; old=[(v.GetNetname(),*xy(v.GetPosition())) for v in vias]
    def tr(n,l,x,y,u,w):
        t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(OX+x),mm(OY-y))); t.SetEnd(pcbnew.VECTOR2I(mm(OX+u),mm(OY-w))); t.SetLayer(l); t.SetWidth(mm(CLS[cls(n)][0])); t.SetNet(b.FindNet(n)); b.Add(t)
    ends={}
    for a in lines:
        n=nets[int(a[1])]
        if a[0]=='B': bad.append(n)
        elif a[0]=='T': x,y,u,w=map(float,a[3:]); tr(n,S[int(a[2])],x,y,u,w); [ends.setdefault((n,round(p,3),round(q,3)),set()).add(int(a[2])) for p,q in((x,y),(u,w))]
    for a in lines:
        if a[0]!='V': continue
        n=nets[int(a[1])]; x,y=map(float,a[2:]); c=[(math.hypot(x-p,y-q),p,q) for m,p,q in old if m==n and math.hypot(x-p,y-q)<.33]
        if c:                                                # a via of the same net is already here: use it
            d,p,q=min(c)
            if d>.02: [tr(n,S[l],x,y,p,q) for l in (ends.get((n,round(x,3),round(y,3))) or {li for li,l_ in enumerate(S) for q in b.GetPads() if q.GetNetname()==n and q.IsOnLayer(l_) and q.HitTest(pcbnew.VECTOR2I(mm(OX+x),mm(OY-y)))})]
            continue
        old.append((n,x,y)); t=pcbnew.PCB_VIA(b); t.SetPosition(pcbnew.VECTOR2I(mm(OX+x),mm(OY-y))); t.SetWidth(mm(via[0])); t.SetDrill(mm(via[1])); t.SetNet(b.FindNet(n)); b.Add(t)
    for x,y,r in heads:                                      # no copper under the screw heads on the two outer layers
        z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True) if hasattr(z,'SetDoNotAllowCopperPour') else z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls); o=z.Outline(); o.NewOutline()
        for i in range(36): o.Append(pcbnew.VECTOR2I(mm(OX+x+(r-.12)*math.cos(i*math.pi/18)),mm(OY-y+(r-.12)*math.sin(i*math.pi/18))))
        b.Add(z)
    print('not clean:',bad); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(dst); shutil.copy(src.replace('.kicad_pcb','.kicad_pro'),dst.replace('.kicad_pcb','.kicad_pro')); return bad
CFG=dict(drive_W=dict(layers=(0,2,4,5,6,7),planes=('GND','VBUS')),hand_drive=dict(layers=(0,2,3,5),planes=('GND','+18V')),relink=dict(layers=(0,2,3,5),planes=('GND','VBUS')),power_switch=dict(layers=(0,2,3,5),planes=('GND','VBUS')),power_supply=dict(layers=(0,2,3,5),planes=('GND','VBUS')))
if __name__=='__main__' and len(sys.argv)>3: run(sys.argv[1]+'.kicad_pcb',sys.argv[1]+'_r.kicad_pcb',**{sys.argv[2]:sys.argv[3]},**CFG.get(sys.argv[1],{}))
elif __name__=='__main__': run(sys.argv[1]+'.kicad_pcb',sys.argv[1]+'_r.kicad_pcb',it=int(sys.argv[2]) if len(sys.argv)>2 else 40)
