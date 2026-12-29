import pcbnew
b=pcbnew.LoadBoard('final/power_switch.kicad_pcb'); mm=pcbnew.ToMM; F=pcbnew.FromMM; N=b.FindNet('V12F'); u=[f for f in b.GetFootprints() if 'BQ76952' in f.GetValue()][0]
for p in u.Pads():
    if p.GetNumber() in('1','2','3'): p.SetNet(N)
n=0
for t in list(b.GetTracks()):
    if t.GetNetname()=='V13F' and t.Type()!=pcbnew.PCB_VIA_T and t.GetLayer()==pcbnew.B_Cu:
        s,e=t.GetStart(),t.GetEnd()
        if min(mm(s.y),mm(e.y))>89.9 and mm(s.x)<82 and mm(e.x)<82: b.Delete(t); n+=1
t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(F(80.62),F(90.75))); t.SetEnd(pcbnew.VECTOR2I(F(80.62),F(92.25))); t.SetWidth(F(.1)); t.SetLayer(pcbnew.B_Cu); t.SetNet(N); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save('final/power_switch.kicad_pcb'); print('removed',n)
