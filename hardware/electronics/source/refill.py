import pcbnew,sys,math
n,cl=sys.argv[1],float(sys.argv[2]); b=pcbnew.LoadBoard(f'final/{n}.kicad_pcb'); mm=pcbnew.FromMM
HV=lambda n:n in('VBUS','BATF','BATP','KEYED','B0') or n.startswith(('PH_','SW_','B_','VI','SW12','SW24','SW18'))
outer=(pcbnew.F_Cu,pcbnew.B_Cu)
new=[]
for z in list(b.Zones()):
    if z.GetIsRuleArea(): continue
    ls=list(z.GetLayerSet().CuStack()); o=[l for l in ls if l in outer]; i=[l for l in ls if l not in outer]
    if o and i:   # split so that the outer face gets its own clearance
        q=z.Duplicate(); s=pcbnew.LSET(); [s.AddLayer(l) for l in o]; q=q.Cast() if hasattr(q,'Cast') else q; q.SetLayerSet(s); b.Add(q); new.append(q)
        s=pcbnew.LSET(); [s.AddLayer(l) for l in i]; z.SetLayerSet(s)
    elif o: new.append(z)
for z in new: z.SetLocalClearance(mm(max(cl,z.GetLocalClearance()/1e6)))
# no copper pour close to the grounded screws
for f in b.GetFootprints():
    for q in f.Pads():
        if q.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH and q.GetDrillSize().x>mm(1.2):
            r=q.GetDrillSize().x/2+mm(.6); c=q.GetPosition(); a=pcbnew.ZONE(b); a.SetIsRuleArea(True); a.SetDoNotAllowZoneFills(True) if hasattr(a,'SetDoNotAllowZoneFills') else a.SetDoNotAllowCopperPour(True); a.SetDoNotAllowTracks(False); a.SetDoNotAllowVias(False); a.SetDoNotAllowPads(False); a.SetDoNotAllowFootprints(False); a.SetLayerSet(pcbnew.LSET.AllCuMask()); o=a.Outline(); o.NewOutline()
            for k in range(36): t=k*math.pi/18; o.Append(int(c.x+r*math.cos(t)),int(c.y+r*math.sin(t)))
            b.Add(a)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f'v2/{n}.kicad_pcb')
