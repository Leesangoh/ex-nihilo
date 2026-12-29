"""Small sensor boards and films: list of parts with nets, outline, places, then every net is drawn by a search on a fine grid. Two copper layers."""
import pcbnew,sys,os,math,heapq,shutil,collections,numpy as np,shapely
from shapely.geometry import Point,box,Polygon,LineString
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from kb import Design,erc; from pcb import simplefp,V2,mm as nm; from drive import EX,R0402,C0402,C0603
from addcap import shape,poly
FPD='/usr/share/kicad/footprints/'; F=pcbnew.FromMM; MM=pcbnew.ToMM
X2='Package_SON:Texas_X2SON-4-1EP_1.1x1.4mm_P0.5mm_EP0.8x0.6mm'; QF='Package_DFN_QFN:MPS_QFN-16_3x3mm_P0.5mm'; DF='Package_DFN_QFN:Diodes_DFN1006-3'; S23='Package_TO_SOT_SMD:SOT-23'
def padfp(n):
    if n.startswith('MPS'): return pcbnew.FootprintLoad('./exn.pretty',n)
    k,a=n.split('_',1) if '_' in n else (n,''); 
    if k=='FFC10': return simplefp(n,[(i+1,(i-4.5)*.5,0,.3,4.) for i in range(10)])
    if k=='ROW': c,p,w,h=a.split('x'); c=int(c); return simplefp(n,[(i+1,(i-(c-1)/2)*float(p),0,float(w),float(h)) for i in range(c)])
    if k=='GRID': c,p,q,w,h=a.split('x'); c=int(c); return simplefp(n,[(i+1,(i%c-(c-1)/2)*float(p),(i//c-.5)*float(q),float(w),float(h)) for i in range(2*c)])
    if k=='PAD': w,h=a.split('x'); return simplefp(n,[(1,0,0,float(w),float(h))])
class B:
    def __init__(s,name,title,note,outline,thick=.2,clr=.1,w=.1,edge=.17): s.d=Design(name,title,note); s.o=outline; s.pos={}; s.n=name; s.thick=thick; s.clr,s.w,s.edge=clr,w,edge; s.cnt=collections.Counter(); s.wide={}
    def add(s,p,sym,val,fp,nets,x,y,rot=0,side=0,lib='Device',mpn='',h=None):
        s.cnt[p]+=1; r=f'{p}{s.cnt[p]}'; s.d.add(r,lib,sym,val,fp,nets,'1 '+s.d.title,mpn,height=h); s.pos[r]=(x,y,rot,side); return r
    def C(s,val,a,b,x,y,rot=0,side=0,fp=C0402): return s.add('C','C',val,fp,{1:a,2:b},x,y,rot,side,h=.55)
    def R(s,val,a,b,x,y,rot=0,side=0,mpn=''): return s.add('R','R',val,R0402,{1:a,2:b},x,y,rot,side,mpn=mpn,h=.4)
    def angle(s,x,y,rot=0,side=0,cs='CS',fp=QF): return s.add('U','MA600A','MA600A',fp,dict(AVDD='+3V3',DVDD='+3V3',SCLK='SCK',COPI='MOSI',CIPO='MISO',CS=cs,GND='GND',TEST='GND',IO1=None,IO2=None,IO3=None,IO4=None,IO5=None,IO6=None,CK100=None),x,y,rot,side,EX,'MA600AGQE-0000',.9)
    def build(s):
        d=s.d; d.flags=[n for n in ('+3V3','GND','HALL_V') if any(n in p['nets'].values() for p in d.parts)]; d.write_sch(f'{s.n}.kicad_sch'); v=erc(f'{s.n}.kicad_sch','e.json'); er=[x for x in v if x['severity']=='error']; print(s.n,len(d.parts),'parts, circuit errors',len(er),[(x['type'],[i['description'][:50] for i in x['items']]) for x in er[:3]])
        b=pcbnew.CreateEmptyBoard() if hasattr(pcbnew,'CreateEmptyBoard') else pcbnew.BOARD(); b.SetCopperLayerCount(2); b.GetDesignSettings().SetBoardThickness(F(s.thick)); N={}
        for n in sorted(d.nets()): q=pcbnew.NETINFO_ITEM(b,n); b.Add(q); N[n]=q
        for g in [s.o.exterior,*s.o.interiors]:
            c=list(g.coords)
            for p,q in zip(c[:-1],c[1:]): l=pcbnew.PCB_SHAPE(b); l.SetShape(pcbnew.SHAPE_T_SEGMENT); l.SetStart(V2(*p)); l.SetEnd(V2(*q)); l.SetLayer(pcbnew.Edge_Cuts); l.SetWidth(F(.05)); b.Add(l)
        for p in d.parts:
            l,n=p['fp'].split(':'); f=padfp(n) if l=='exn' else pcbnew.FootprintLoad(FPD+l+'.pretty',n); b.Add(f); f.SetFPID(pcbnew.LIB_ID(l,n)); f.SetReference(p['ref']); f.SetValue(p['val']); x,y,rot,side=s.pos[p['ref']]; f.SetPosition(V2(0,0))
            if side: f.SetLayerAndFlip(pcbnew.B_Cu)
            f.SetOrientationDegrees(rot); f.SetPosition(V2(x,y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
            for q in f.Pads():
                n=p['nets'].get(q.GetNumber())
                if n: q.SetNet(N[n])
        s.b=b; s.route(*getattr(s,'grid',(.05,.15,.1))); 
        f=f'final/{s.n}.kicad_pcb'; os.makedirs('final',exist_ok=True); b.Save(f); s.pro(f); b=pcbnew.LoadBoard(f)
        for l in (pcbnew.F_Cu,pcbnew.B_Cu):
            if 'GND' not in N: break
            z=pcbnew.ZONE(b); z.SetLayer(l); z.SetNet(b.FindNet('GND')); z.SetLocalClearance(F(s.clr+.02)); z.SetMinThickness(F(.1)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); o=z.Outline(); o.NewOutline(); [o.Append(V2(*p)) for p in s.o.exterior.coords[:-1]]
            if 'GND' in N: b.Add(z)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones()); os.makedirs('final',exist_ok=True); f=f'final/{s.n}.kicad_pcb'; b.Save(f); s.pro(f); shutil.copy(f'{s.n}.kicad_sch',f'final/{s.n}.kicad_sch')
        import subprocess,json; subprocess.run(['kicad-cli','pcb','drc','--schematic-parity','--severity-error','--format','json','-o','/tmp/ds.json',f],capture_output=True); v=json.load(open('/tmp/ds.json')); E=[x for x in v['violations'] if x['severity']=='error']; print('   board errors',dict(collections.Counter(x['type'] for x in E)),'open',len(v['unconnected_items']))
        for x in E[:6]+v['unconnected_items'][:4]: print('     ',x['type'],x['description'][-60:],[(i['description'][:44],round(i['pos']['x']-100,2),round(100-i['pos']['y'],2)) for i in x['items']])
        return not E and not v['unconnected_items']
    def pro(s,f):
        import json; j=json.load(open('drive_S.kicad_pro')); r=j['board']['design_settings'].setdefault('rules',{}); r.update(min_clearance=s.clr-.01,min_copper_edge_clearance=s.edge-.05 if s.thick<.5 else .2,min_track_width=.09,min_via_diameter=.25,min_via_annular_width=.05,min_through_hole_diameter=.15,min_hole_to_hole=.15,min_hole_clearance=.1); json.dump(j,open(f.replace('.kicad_pcb','.kicad_pro'),'w')); shutil.copy(f.replace('.kicad_pcb','.kicad_pro'),f'{s.n}.kicad_pro')
    def route(s,g=.05,via=.15,drill=.1):
        b=s.b; L=[pcbnew.F_Cu,pcbnew.B_Cu]; x0,y0,x1,y1=s.o.bounds; X,Y=np.meshgrid(np.arange(x0,x1+g,g),np.arange(y0,y1+g,g)); P=shapely.points(X.ravel(),Y.ravel()); n,m=X.shape; flip=lambda q:shapely.transform(q,lambda c:np.stack([c[:,0]-100,100-c[:,1]],1)); items=[]
        for f in b.GetFootprints():
            for q in f.Pads():
                for k,l in enumerate(L):
                    if q.IsOnLayer(l): items.append([q.GetNetname(),{k},flip(shape(q,l)),True])
        nets=[x for x in sorted({i[0] for i in items if i[0]})]; bad=[]; ins=shapely.contains(s.o.buffer(-s.edge),P)
        size={x:unary_union([i[2] for i in items if i[0]==x]).minimum_rotated_rectangle.length for x in nets}; order=sorted(nets,key=lambda x:(x=='GND',x=='+3V3',size[x]))
        hist=np.zeros((2,n*m)); tries=collections.Counter(); todo=collections.deque(order); done=[]
        while todo:
            net=todo.popleft(); w=s.wide.get(net,s.w); idx=[i for i in items if i[0]==net]
            while True:
                idx=[i for i in items if i[0]==net]; par=list(range(len(idx)))
                def root(a):
                    while par[a]!=a: a=par[a]
                    return a
                for a in range(len(idx)):
                    for c in range(a):
                        if idx[a][1]&idx[c][1] and root(a)!=root(c) and idx[a][2].distance(idx[c][2])<.005: par[root(a)]=root(c)
                cl=collections.defaultdict(list); [cl[root(a)].append(idx[a]) for a in range(len(idx))]
                if len(cl)<2: break
                st=min(cl.values(),key=lambda c:sum(i[2].area for i in c)); rest=[i for c in cl.values() if c is not st for i in c]
                fr=[];own=[];me=[];vf=shapely.contains(s.o.buffer(-s.edge-via+.05),P)
                for k in (0,1):
                    o=[i[2] for i in items if i[0]!=net and k in i[1] and i[3]!='soft']; O=unary_union(o); shapely.prepare(O); D=shapely.distance(P,O) if o else np.full(n*m,9.); fr.append(ins&(D>=w/2+s.clr-1e-6)); vf&=D>=via+s.clr-1e-6
                    U=unary_union([i[2] for i in rest if k in i[1]]); shapely.prepare(U); own.append(shapely.contains(U,P)); U=unary_union([i[2] for i in st if k in i[1]]); shapely.prepare(U); me.append(shapely.contains(U,P))
                import ctypes as ct; Z=ct.CDLL('./maze.so'); u8=lambda a:np.concatenate(a).astype(np.uint8); A_=[u8(fr),u8(own),u8(me),vf.astype(np.uint8)]; H_=hist.astype(np.float32).ravel(); O_=np.zeros(2*n*m,np.int32); V_=lambda a:a.ctypes.data_as(ct.c_void_p); c_=Z.maze(n,m,*[V_(a) for a in A_],V_(H_),V_(O_),2*n*m); path=[(int(x)//(n*m),int(x)%(n*m)) for x in O_[:c_][::-1]]; end=path[-1] if c_ else None
                if end is None:                                    # nobody gives way by itself: take out the drawn nets nearest to this one and draw them again later
                    tries[net]+=1
                    if tries[net]>14: bad.append(net); break
                    U=unary_union([i[2] for i in idx]); near=sorted({i[0] for i in items if i[0]!=net and i[3]!=True and i[2].distance(U)<.6}); near=near or sorted({i[0] for i in items if i[3]!=True and i[0]!=net})
                    if not near: bad.append(net); break
                    kill=near if tries[net]>5 else near[:3] if tries[net]%2 else near[-3:]
                    for i in items:
                        if i[0] in kill and i[3]!=True:
                            for k in i[1]: hist[k]+=.25*shapely.contains(i[2].buffer(.1),P)
                    items=[i for i in items if i[0] not in kill or i[3]==True]; [todo.append(x) for x in kill if x not in todo]; continue
                r=path; pt=lambda u:(float(X.ravel()[u[1]]),float(Y.ravel()[u[1]])); k=0
                while k<len(r)-1:
                    a,q=r[k],r[k+1]
                    if a[0]!=q[0]: items.append([net,{0,1},Point(pt(a)).buffer(via),('V',pt(a))]); k+=1; continue
                    e=k+1; dr=q[1]-a[1]
                    while e+1<len(r) and r[e+1][0]==a[0] and r[e+1][1]-r[e][1]==dr: e+=1
                    items.append([net,{a[0]},LineString([pt(a),pt(r[e])]).buffer(w/2),('T',pt(a),pt(r[e]),w,a[0])]); k=e
        for i in items:
            if i[3] is True: continue
            if i[3][0]=='V': t=pcbnew.PCB_VIA(b); t.SetPosition(V2(*i[3][1])); t.SetWidth(F(2*via)); t.SetDrill(F(2*drill))
            else: t=pcbnew.PCB_TRACK(b); t.SetStart(V2(*i[3][1])); t.SetEnd(V2(*i[3][2])); t.SetWidth(F(i[3][3])); t.SetLayer(L[i[3][4]])
            t.SetNet(b.FindNet(i[0])); b.Add(t)
        print('   not drawn:',bad)
def circ(r,x=0,y=0): return Point(x,y).buffer(r,48)
SPI=['+3V3','GND','SCK','MISO','MOSI','CS']
def out(name,title,length,note):
    """strip with the angle chip at one end and six solder pads at the other: output angle of a joint motor"""
    s=B(name,title,note,box(-2.05,-2.05,2.05,length-1.85)); s.angle(0,0,0); s.C('100n','+3V3','GND',-.75,2.75,90); s.C('1u','+3V3','GND',.75,2.75,90); s.add('J','PADS6','to J3 of the drive','exn:ROW_6x0.55x0.3x1.3',{i+1:x for i,x in enumerate(SPI)},0,length-1.85-.95,0,0,EX); return s
def finger():
    L=30.; o=circ(5.2).union(box(-13.5-L,-1.5,0,1.5)).union(box(-13.5-L-6.5,-2.75,-13.5-L,2.75)).difference(circ(1.25)); s=B('sense_finger','Finger motor film','three Hall latches for the field, one angle chip for the joint, heat cut-off. The end fits the 10 pin socket of the hand board',o); s.w=.1
    for i in range(3): a=math.radians(96*i); s.add('U','DRV5011','DRV5011DMR',X2,{1:'HALL_V',2:'GND',3:None,4:'H'+'UVW'[i],5:'GND'},3.45*math.cos(a),3.45*math.sin(a),96*i,0,'exs.kicad_sym','DRV5011ADDMRR',.4)
    s.angle(3.21,0,0,1,'CS','exn:MPS_QFN16_short'); s.C('100n','+3V3','GND',0,3.2,0,1); s.C('1u','+3V3','GND',0,-3.2,0,1); s.C('100n','HALL_V','GND',-6.4,.6,0,1)
    cut(s,-8.6,0); s.add('J','CONN10','to J4x of the hand board','exn:FFC10',{1:'+3V3',2:'GND',3:'HU',4:'HV',5:'HW',6:'SCK',7:'MISO',8:'MOSI',9:'CS',10:'GND'},-13.5-L-4.3,0,90,0,EX); return s
def cut(s,x,side):
    """three PTC sensors in the winding (120 C, in series) pull the gate down while they are cold. Hot: the transistor opens, the Hall sensors lose their supply, the controller sees an impossible code and stops the motor"""
    s.add('J','CONN2','PTC chain','exn:ROW_2x1.2x0.8x1.0',{1:'GATE',2:'GND'},x+2.2,0,90,side,EX); s.R('2.2k','+3V3','GATE',x-.6,-.6,0,1); s.add('Q','Q_PMOS_GSD','DMP21D0UFB4',DF,{'G':'GATE','S':'+3V3','D':'HALL_V'},x-.6,.6,0,1,'Transistor_FET','DMP21D0UFB4-7B',.4)
def palm():
    L=30.; o=circ(8).union(box(-16-L,-1.9,0,1.9)).union(box(-16-L-6.5,-2.75,-16-L,2.75)).difference(circ(1.25)); s=B('sense_palm','Palm motor film','three Hall latches, heat cut-off, six pads for the wires of the angle chip',o)
    for i in range(3): a=math.radians(96*i); s.add('U','DRV5011','DRV5011DMR',X2,{1:'HALL_V',2:'GND',3:None,4:'H'+'UVW'[i],5:'GND'},4.3*math.cos(a),4.3*math.sin(a),96*i,0,'exs.kicad_sym','DRV5011ADDMRR',.4)
    s.C('100n','HALL_V','GND',2.2,0,90,1); cut(s,-11.5,0); s.add('J','PADS6','angle chip','exn:GRID_3x1.2x1.7x0.8x1.1',{1:'+3V3',2:'GND',3:'SCK',4:'MISO',5:'MOSI',6:'CS'},-5.2,0,90,1,EX); s.add('J','CONN10','to J4x of the hand board','exn:FFC10',{1:'+3V3',2:'GND',3:'HU',4:'HV',5:'HW',6:'SCK',7:'MISO',8:'MOSI',9:'CS',10:'GND'},-16-L-4.3,0,90,0,EX); return s
def palm_angle():
    s=B('sense_palm_angle','Palm motor angle chip','joint angle of the palm motors, beside the ring magnet',box(-2.15,-2.05,3.55,2.05),.4); s.angle(0,0,0); s.C('100n','+3V3','GND',2.6,.9,90,0); s.C('1u','+3V3','GND',2.6,-.9,90,0); s.add('J','PADS6','to the film of the motor','exn:GRID_3x1.2x1.9x0.8x1.2',{1:'+3V3',2:'GND',3:'SCK',4:'MISO',5:'MOSI',6:'CS'},.6,0,0,1,EX); return s
def wrist_motor():
    o=circ(11.4).difference(circ(6.95)); s=B('sense_wrist_motor','Wrist motor angle ring','rotor angle of the wrist motor',o,.8,.12,.12,.27); s.angle(9.1,0,0); s.C('100n','+3V3','GND',8.7,3.2,20); s.C('1u','+3V3','GND',8.7,-3.2,-20); s.add('J','PADS6','to J6 of drive_W','exn:ROW_6x1.0x0.6x1.6',{i+1:x for i,x in enumerate(SPI)},-9.2,0,90,1,EX)
    for i in range(3): a=math.radians(30+120*i); s.add('J','PAD1','UVW'[i]+' joint','exn:PAD_1.6x1.6',{1:'PH_'+'UVW'[i]},9.3*math.cos(a),9.3*math.sin(a),0,0,EX)
    return s
def rods():
    s=B('sense_wrist_rods','Wrist rod position','four field sensors for each rod, one converter each. The screw stops at x 4.3',box(-16.5,-19.1,16.5,7.4).difference(unary_union([circ(.85,x,y) for x in(-4.3,4.3) for y in(-15.1,4.9)])),1.2,.15,.15,.3); s.grid=(.1,.25,.125)
    for r,x in(('A',12.7),('B',-12.7)):
        for i,y in enumerate((-10.,-5.,0.,5.)): s.add('U','DRV5055A4xDBZxQ1','DRV5055A4',S23,{1:'+3V3',2:f'{r}{i}',3:'GND'},x,y,0,0,'Sensor_Magnetic','DRV5055A4QDBZR',1.1); s.C('10n','+3V3','GND',x-3.0*(1 if x>0 else -1),y,90)
        q=1 if x>0 else -1; s.add('U','ADC124S021','ADC124S021','Package_SO:MSOP-10_3x3mm_P0.5mm',{'CS':'CS_'+r,'VA':'+3V3','GND':'GND','IN1':r+'0','IN2':r+'1','IN3':r+'2','IN4':r+'3','DIN':'MOSI_'+r,'DOUT':'MISO_'+r,'SCLK':'SCK_'+r},5.2*q,-2.7,0,0,'exs.kicad_sym','ADC124S021CIMM',1.1); s.C('1u','+3V3','GND',5.2*q,1.2,0)
        s.add('J','PADS6','to J3 of drive_W, rod '+r.lower(),'exn:ROW_6x1.2x0.7x1.6',{1:'+3V3',2:'GND',3:'SCK_'+r,4:'MISO_'+r,5:'MOSI_'+r,6:'CS_'+r},8.2*q,-17.6,0,0,EX)
    return s
def pack():
    s=B('battery_tap','Battery pack board','a 0.5 A fuse in every cell wire, two temperature sensors, seat for the 100 A bolt fuse. The battery current never touches the copper of this board',box(-37,-31.25,37,31.25).difference(unary_union([circ(2.7,x,-20.) for x in(-15,15)]+[circ(1.6,x,y) for x in(-33.5,33.5) for y in(-27.7,27.7)])),1.6,.25,.25,.5)
    for i in range(14):
        x=(i-6.5)*4.5; s.add('J','PAD1',f'cell wire B{i}','exn:ROW_1x3x2.4x4',{1:f'C{i}'},x,24.6,0,0,EX); s.add('F','Fuse','0.5A 125V','Fuse:Fuse_1206_3216Metric',{1:f'C{i}',2:f'B{i}'},x,17.6,90,0,'Device','Littelfuse 0466.500NRHF',.7)
    s.grid=(.2,.3,.15)
    for i,x in ((1,-29.5),(2,29.5)): s.add('J','CONN2',f'temperature sensor {i}, 103AT-2','exn:ROW_2x3x2x3',{1:f'NTC{i}',2:'B0'},x,4,90,0,EX)
    s.add('J','CONN16','to CELL TAPS of the switch board','Connector_JST:JST_SHL_SM16B-SHLS-TF_1x16-1MP_P1.00mm_Horizontal',{i+1:n for i,n in enumerate([f'B{i}' for i in range(14)]+['NTC1','NTC2'])},0,-4.,0,0,EX); return s
def contacts():
    s=B('battery_contacts','Battery signal contacts','eight gold pads. Two of these sit in the plug of the battery (bare pads), two in the socket of the power box (with spring pins on the pads)',box(-1.55,-7.25,1.55,7.25),1.,.2,.3,.25); s.grid=(.1,.25,.125)
    for i in range(8): s.add('J','PAD1',f'contact {i+1}','exn:PAD_1.8x1.2',{1:f'W{i+1}'},0,(i-3.5)*1.8,0,0,EX); s.add('J','PAD1',f'wire {i+1}','exn:PAD_1.8x1.2',{1:f'W{i+1}'},0,(i-3.5)*1.8,0,1,EX)
    return s
ALL=dict(battery_contacts=contacts,battery_tap=pack,sense_out_F=lambda:out('sense_out_F','Output angle, motor F',17.,'0.2 mm flexible, stiffener under the chip'),sense_out_M=lambda:out('sense_out_M','Output angle, motor M',14.,'0.2 mm flexible, stiffener under the chip'),sense_out_S=lambda:out('sense_out_S','Output angle, motors S, XS and L',12.,'0.2 mm flexible, stiffener under the chip'),sense_finger=finger,sense_palm=palm,sense_palm_angle=palm_angle,sense_wrist_motor=wrist_motor,sense_wrist_rods=rods)
if __name__=='__main__':
    ok={}
    for n in (sys.argv[1:] or ALL): ok[n]=ALL[n]().build()
    print(ok)
