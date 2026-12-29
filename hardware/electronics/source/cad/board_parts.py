import pcbnew,json,sys
H={'C_0402':.55,'R_0402':.4,'L_0402':.55,'C_0603':.9,'R_0603':.5,'C_0805':1.35,'R_0805':.65,'C_1206':1.8,'R_1206':.65,'R_2010':.65,'R_2512':.7,'C_1210':2.7,'EPC_QFN':.65,'TSOT-23-8':1.0,'SOT-363':1.1,'LED_0402':.6,'VSON-10':1.0,'WSON-6':.8,'DFN-8':1.0,'MPS_QFN':.95,'Crystal_SMD_2016':.6,'ST_WLCSP':.6,'L_Changjiang_FNR4012':1.2,'L_Changjiang_FNR4030':3.0,'Hirose_FH12':2.0,'Texas_RRW':.8,'QFN-48':.9,'SOT-23-6':1.45,'SOT-353':1.1,'JST_GH_SM06':4.1,'SOT-23-8':1.45,'FPC4':.3,'PADS':.0,'PHASE':.0,'POWER':.0,'TestPoint':.0,'PWR2':0,'FUSE456':4.6,'AMASS_XT60':16.0,'Infineon_PG-HSOF':2.3,'CP_Radial_D16':26,'D_SOD-123':1.25,'LUG':0,'STUD':0,'SOT-23':1.1,'FUSE881':12,'SOIC-8':1.75,'PinHeader_2x10':8.0,'PinSocket_2x10':4.3,'D_SMC':2.6,'AMASS_XT30U':12,'AMASS_XT30PW':6,'TQFP-48':1.2,'JST_SHL':2,'JST_GH_BM':4.3,'TDSON-8':1.1,'L_Bourns_SRP1245':4.8,'L_Bourns_SRP7028':2.8,'JST_VH':9,'Texas_RGY':1.0,'D_SOD-323':1.1,'CP_EIA-3528':2.1,'Crystal_SMD_3225':.8,'HTSOP':1.2}
K=sorted(H,key=len,reverse=True)
out={}
for n in ['drive_L','drive_F','drive_M','drive_S','drive_XS','drive_W','hand_drive','power_switch','power_supply']:
    b=pcbnew.LoadBoard(f'../../boards/{n}.kicad_pcb'); L=[]
    for f in b.GetFootprints():
        fp=f.GetFPIDAsString().split(':')[-1]; k=next((k for k in K if fp.startswith(k)),None)
        if fp=='' : k='';h=0
        elif k is None: print('??',fp); h=1
        else: h=H[k]
        r=f.GetOrientationDegrees(); fl=f.IsFlipped(); p=f.GetPosition()
        g=f.Duplicate(); 
        if fl: g.Flip(g.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        g.SetOrientationDegrees(0); q=g.GetPosition(); bb=None
        for d in g.GraphicalItems():
            if d.GetLayer()==pcbnew.F_Fab and d.GetClass()=='PCB_SHAPE':
                x=d.GetBoundingBox(); 
                if bb is None: bb=x
                else: bb.Merge(x)
        if bb is None:
            for d in g.Pads():
                x=d.GetBoundingBox()
                if bb is None: bb=x
                else: bb.Merge(x)
        w,hh=(bb.GetWidth()/1e6-.1,bb.GetHeight()/1e6-.1) if bb else (0,0); ox=(bb.GetCenter().x-q.x)/1e6 if bb else 0; oy=(bb.GetCenter().y-q.y)/1e6 if bb else 0
        L.append(dict(ref=f.GetReference(),val=f.GetValue(),fp=fp,k=k,side='B' if fl else 'T',x=p.x/1e6-100,y=100-p.y/1e6,r=r,w=round(w,2),h=round(hh,2),ox=round(ox,2),oy=round(-oy,2),z=h,
          pads=[(d.GetNumber(),round(d.GetPosition().x/1e6-100,3),round(100-d.GetPosition().y/1e6,3),d.GetNetname(),round(d.GetSizeX()/1e6,2),round(d.GetSizeY()/1e6,2)) for d in f.Pads()] if len(list(f.Pads()))<12 else []))
    out[n]=L
json.dump(out,open('parts.json','w'))
