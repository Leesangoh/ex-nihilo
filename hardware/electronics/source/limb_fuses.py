"""power_switch: pads for the limb fuses PROSEMI DHC45-40A (11.2 x 5 x 5 mm, 1500 A at 60 V DC) in place of 10.3 x 3.2 mm fuses that break only 500 A at 72 V.
FB8 gets the same pads for a Littelfuse 885, 5 A. Two of the seven move by half a millimetre, seven small parts make room, and the nets at them are routed again.    python limb_fuses.py IN.kicad_pcb OUT.kicad_pcb"""
import sys, pcbnew
SH = {'FB1': (0., 3.3), 'FB2': (-.55, 3.4), 'FB5': (.65, 3.3)}; mm = pcbnew.FromMM; b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    if f.GetReference() in [f'FB{i}' for i in range(1, 9)]:
        dy, w = SH.get(f.GetReference(), (0., 3.8)); q = f.GetPosition(); f.SetPosition(pcbnew.VECTOR2I(q.x, q.y + mm(dy))); f.SetValue('40A 60V 1.5kA' if f.GetReference() != 'FB8' else '5A 500V 1.5kA'); f.SetFPID(pcbnew.LIB_ID('exn', 'FUSE45'))
        for p in f.Pads(): s = -1 if p.GetNumber() == '1' else 1; p.SetSize(pcbnew.VECTOR2I(mm(3.), mm(w))); p.SetFPRelativePosition(pcbnew.VECTOR2I(mm(4.4 * s), 0))
NUDGE = {'Q1': -.6, 'NT1': -.65, 'R20': -.5, 'C17': -.4, 'C18': -.4, 'R17': .5, 'D1': .35, 'C8': .6, 'C10': .6}      # small parts beside FB2 and FB5 make room for the 5 mm wide body
for f in b.GetFootprints():
    if f.GetReference() in NUDGE: q = f.GetPosition(); f.SetPosition(pcbnew.VECTOR2I(q.x + mm(NUDGE[f.GetReference()]), q.y + (mm(.15) if f.GetReference() == 'R20' else 0)))
t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(77.4), mm(96.6))); t.SetEnd(pcbnew.VECTOR2I(mm(77.9), mm(96.6))); t.SetWidth(mm(.3)); t.SetLayer(pcbnew.F_Cu); t.SetNet(b.FindNet('BATF')); b.Add(t)
for t in [t for t in b.GetTracks() if t.GetNetname() == 'B0' and t.Type() != pcbnew.PCB_VIA_T and abs(t.GetStart().x - mm(72.25)) < mm(.06) and abs(t.GetStart().y - mm(96.35)) < mm(.06)]: b.Delete(t)
AGAIN = 'B12 NTC2 BMS_3V3 +3V3 B0 REGIN BREG BMS_BAT_D B5 B6 B13 V7F V8F V9F V10F SDA PACK_S'.split()                       # these nets are drawn again by myroute.py
for t in [t for t in b.GetTracks() if t.GetNetname() in AGAIN and not (t.GetNetname() == 'B0' and t.GetPosition().y > mm(105))]: b.Delete(t)      # the many vias of the battery minus stay
for f in b.GetFootprints():                                                     # the two vias behind each fuse get a short track to the new pad
    if f.GetReference() in [f'FB{i}' for i in range(1, 9)]:
        q = next(p for p in f.Pads() if p.GetNumber() == '2')
        for v in [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == q.GetNetname() and abs(t.GetPosition().x - q.GetPosition().x) < mm(2) and 0 < t.GetPosition().y - q.GetPosition().y < mm(4)]:
            t = pcbnew.PCB_TRACK(b); t.SetStart(v.GetPosition()); t.SetEnd(pcbnew.VECTOR2I(v.GetPosition().x + (mm(.3) if v.GetPosition().x < q.GetPosition().x else -mm(.3)), q.GetPosition().y + mm(1.))); t.SetWidth(mm(.45)); t.SetLayer(pcbnew.F_Cu); t.SetNet(v.GetNet()); b.Add(t)
for f in b.GetFootprints():                                                     # true outline of the body as courtyard
    if f.GetReference() in [f'FB{i}' for i in range(1, 9)]:
        for g in [g for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_CrtYd]: f.Remove(g)
        q = pcbnew.PCB_SHAPE(f); q.SetShape(pcbnew.SHAPE_T_RECT); q.SetLayer(pcbnew.F_CrtYd); q.SetWidth(mm(.05)); c = f.GetPosition(); q.SetStart(pcbnew.VECTOR2I(c.x - mm(2.55), c.y - mm(5.95))); q.SetEnd(pcbnew.VECTOR2I(c.x + mm(2.55), c.y + mm(5.95))); f.Add(q)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[2], b)
