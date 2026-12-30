import json,math,re,sys
P='project/'
D=json.load(open('parts.json')); f=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if abs(v)>1e-4 else '0'
Z=dict(s=46.6,m=49.3,f=38.5,x=42.9); T=1.4; NAME=dict(s='drive_S',m='drive_M',f='drive_F',x='drive_XS',l='drive_L')
NW=dict(s=12.6,m=16.6,f=16.9,x=11.9); PP=dict(s=14,m=14,f=21,x=7)
def rect(p,g=0,w=None,h=None):
    a=math.radians(p['r']); ox=p['ox']*(1 if p['side']=='T' else -1); oy=p['oy']
    x=p['x']+ox*math.cos(a)-oy*math.sin(a); y=p['y']+ox*math.sin(a)+oy*math.cos(a)
    r=((p['r']+90)%180)-90
    return f"rect({f((w or p['w'])+2*g)}, {f((h or p['h'])+2*g)}, center: [{f(x)}, {f(y)}]"+(f", turn: {f(r)} deg)" if abs(r)>.01 else ')')
mm=lambda s:re.sub(r'rect\(([\d.]+), ([\d.]+), center: \[([-\d.]+), ([-\d.]+)\]',r'rect(\1 mm, \2 mm, center: [\3 mm, \4 mm]',s)
def cls(p):
    k=p['k']
    if k.startswith(('C_','CP_')): return 'cap','#b79a5a'
    if k.startswith('R_'): return ('ntc','#d8b04a') if p['ref']=='TH1' else ('res','#26282c')
    if k in('PHASE','POWER','PADS','TestPoint','FPC4'): return 'pad','#c0642c'
    if k.startswith('L_'): return 'coil','#6d7076'
    return 'chip','#1f2226'
def bodies(k,zt,zb):
    G={}
    for p in D[NAME[k]]:
        if not p['fp'] or p['k'] in('FPC4','POWER') or p['ref']=='J3': continue
        n,c=cls(p); z=p['z'] or .1
        G.setdefault((p['side'],n,c,z),[]).append(p)
    s=[];col=[]
    for (sd,n,c,z,i),L in sorted((K+(i,),L[i:i+30]) for K,L in G.items() for i in range(0,len(L),30)):
        nm=f"{n}_{'front' if sd=='T' else 'back'}_{int(round(z*100))}"+('' if i==0 else 'bcdef'[i//30-1])
        s.append(f"  sketch {nm}_plan on xy({f(zt if sd=='T' else zb)} mm) {{ {nm} = "+' + '.join(mm(rect(p)) for p in L)+' }')
        s.append(f"  {nm} = extrude({nm}_plan, {f(z)} mm{'' if sd=='T' else ', down: true'})")
        col+= [f'  color {nm}.{e} "{c}"' for e in('end','sides')]
    return '\n'.join(s+col)
def board_ring(k):
    fn=P+k+'_board.part.txt'; t=open(fn).read().replace(' mm','') if 0 else open(fn).read()
    zb=Z[k]; zt=zb+T; i=t.index('  // power switches'); j=t.index('  frame seats_a')
    head=t[:i]; head=re.sub(r'\(rect\([\d.]+ mm, 9 mm',f'(rect({NW[k]} mm, 9 mm',head)
    head=head.replace('drive board, data in the parts list.','drive board, KiCad file '+NAME[k]+'. Eight layers.')
    nk=len([p for p in D[NAME[k]] if p['k']=='EPC_QFN'])
    body=f"  // Places and heights of the parts come straight from the board file. The {nk} power chips are at the front, controller and motor angle chip at the rear\n"+bodies(k,zt,zb)+'\n'
    open(fn,'w').write(units(head+body+t[j:]))
def units(t): return t
def front(k):
    fn=P+k+'_front.part.txt'; t=open(fn).read(); zt=Z[k]+T; roof=zt+1.5; L=[p for p in D[NAME[k]] if p['side']=='T']
    tall=[p for p in L if p['z']>=1.2]; gan=[p for p in L if p['k']=='EPC_QFN']; th=[p for p in L if p['ref']=='TH1']
    a=t.index('  sketch cap_plan on'); b=t.index('\n',t.index('  cap_seats = cut'))
    n='  // pocket for the tall parts, more than 0.5 mm clear\n  sketch cap_plan on xy(%s mm) { caps = %s }\n  cap_seats = cut(cap_plan, depth: 0.8 mm)\n'%(f(roof+.8),' + '.join(mm(rect(p,.5)) for p in tall))
    n+='  // Pad that comes down right above the power chips. It squeezes the 0.5 mm heat pad and leads the heat into this housing\n  sketch heat_plan on xy(%s mm) { heat_pads = (%s) - (%s) }\n  heat_pads = extrude(heat_plan, 0.4 mm)\n'%(f(zt+1.15),' + '.join(mm(rect(p,-.1)) for p in gan),' + '.join(mm(rect(p,.45)) for p in tall))
    n+='  sketch sense_plan on xy(%s mm) { sense_pad = %s }\n  sense_pad = extrude(sense_plan, 0.5 mm)'%(f(zt+1.05),mm(rect(th[0],.3)))
    t=t[:a]+n+t[b:]
    if k in 'mf': # the sensor sits where the board has its pads
        for q in('chip','film'):
            t=re.sub(rf'({q}_slot = )(rect\([^\n]*?\]\))( \}})',r'\1turn(\2, -132 deg)\3',t)
    if k=='f': t=t.replace('rect(4.6 mm, 5.6 mm, center: [0, 39.2 mm])','rect(4.6 mm, 8.8 mm, center: [0, 37.6 mm])')
    open(fn,'w').write(t)
def sheet(k):
    fn=P+k+'_heat_sheet.part.txt'; t=open(fn).read(); zt=Z[k]+T; L=[p for p in D[NAME[k]] if p['side']=='T']
    tall=[p for p in L if p['z']>.65]; gan=[p for p in L if p['k']=='EPC_QFN']; th=[p for p in L if p['ref']=='TH1'][0]
    i=t.index('  // power'); j=t.index('  frame o')
    t=t[:i]+f'''  // Leads the heat of the power chips to the front plate and blocks electricity. One piece per chip, 0.5 mm thick. One more joins the temperature sensor to the housing
  sketch plan on xy({f(zt+.65)}) {{ outline = ({' + '.join(rect(p,.2) for p in gan)}) - ({' + '.join(rect(p,.1) for p in tall if p['k']!='EPC_QFN')}) }}
  sheet = extrude(plan, 0.5)
  sketch sense_plan on xy({f(zt+.55)}) {{ sense = {rect(th,.3)} }}
  sense = extrude(sense_plan, 0.5)
'''+t[j:]
    open(fn,'w').write(t)
OUT=dict(s=(15.1,48.02,20,90),m=(22.7,50.72,25,-42),x=(8.5,44.32,10,90))
def sensor(k):
    fn=P+k+'_out_sensor.part.txt'; t=open(fn).read(); i=t.index('  // magnet'); j=t.index('  frame o')
    t=t.replace('magnetic angle sensor chip, flex board','MA600A angle sensor 3 x 3 x 0.9, six line flex board')
    i=t.index('  // magnet'); j=t.index('  frame o'); rot=(lambda s:f'turn({s}, -132 deg)') if k in 'mf' else (lambda s:s)
    if k=='f':
        z=34.55; y0,y1=33.3,39.9
        b=f'''  // Chip lying just outside the magnet ring, at the same middle height
  sketch film_plan on xy({z}) {{ film = {rot(f'rect(3.4, {f(y1-y0)}, center: [0, {f((y0+y1)/2)}])')} }}
  film = extrude(film_plan, 0.3)
  sketch chip_plan on xy({z+.3}) {{ chip = {rot('rect(3, 3, center: [0, 35])')} }}
  chip = extrude(chip_plan, 0.9)
  sketch rise_plan on xy({z}) {{ rise = {rot('rect(3.4, 0.3, center: [0, 39.75])')} }}
  rise = extrude(rise_plan, {f(39.9+.3-z)})
  sketch foot_plan on xy(39.9) {{ foot = {rot('rect(3.4, 4.1, center: [0, 41.65])')} }}
  foot = extrude(foot_plan, 0.3)
'''
    else:
        r,z,_,_=OUT[k]; pr=math.hypot(*[(p['x'],p['y']) for p in D[NAME[k]] if p['ref']=='J3'][0])
        zt=Z[k]+T; y0=r-.1; y1=pr+.6
        b=f'''  // Chip lying just outside the magnet ring, at the same middle height. The flex is soldered straight to the pads of the board
  sketch film_plan on xy({f(zt+.05)}) {{ film = {rot(f'rect(3, {f(y1-y0)}, center: [0, {f((y0+y1)/2)}])')} }}
  film = extrude(film_plan, 0.2)
  sketch chip_plan on xy({f(zt+.25)}) {{ chip = {rot(f'rect(3, 3, center: [0, {f(r+1.5)}])')} }}
  chip = extrude(chip_plan, 0.9)
'''
    t=t[:i]+b+'  color chip.end "#1f2226"\n'+t[j:]; open(fn,'w').write(t)
def scales(k):
    fn=P+k+'_motor_scale.part.txt'; t=open(fn).read().replace('two track scale',f'{PP[k]} pole pairs in one track (as many as the motor)'); open(fn,'w').write(t)
    fn=P+k+'_out_scale.part.txt'; t=open(fn).read().replace('multipole magnet ring','magnet ring').replace('two track scale','magnetised once across the diameter'); open(fn,'w').write(t)
def tabs(k):
    fn=P+k+'_power_tabs.part.txt'; t=open(fn).read(); m=re.search(r'\n    signal = rect\(([\d.]+), ([\d.]+), center: \[0, ([-\d.]+)\][^\n]*',t); L,y=float(m[2]),float(m[3]); z=re.search(r'xy\(([\d.]+)\)',t)[1]
    t=t.replace(m[0],'').replace('power and signal terminals','power terminal'); open(fn,'w').write(t); N=k.upper() if k!='x' else 'XS'
    open(P+k+'_signal_tab.part.txt','w').write(f'''partdown 2
part "{N} signal flex" {{
  material "Polyimide and FR4" (density: 0.0018 g/mm3)
  color "#a06a2c"
  bought
  designation "four line flex board 0.3 mm with 0.5 mm stiffener. Order CANH, CANL, STO_A, STO_B. The minus power wire is also the signal ground"
  // Way out of the housing for data and emergency stop signals. Four 0.05 mm2 wires are soldered to its outer end
  sketch plan on xy({z}) {{ film = rect(1.5, {f(L)}, center: [0, {f(y)}]) }}
  film = extrude(plan, 0.8)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
''')
    fn=P+k+'_motor.asm.txt'; t=open(fn).read()
    t=t.replace(f'  use power_tabs = part("{k}_power_tabs.part")\n',f'  use power_tabs = part("{k}_power_tabs.part")\n  use signal_tab = part("{k}_signal_tab.part")\n').replace('  joint power_tabs_joint = fixed(front.o, power_tabs.o, same_way: true)\n','  joint power_tabs_joint = fixed(front.o, power_tabs.o, same_way: true)\n  joint signal_tab_joint = fixed(front.o, signal_tab.o, same_way: true)\n'); assert 'signal_tab_joint' in t; open(fn,'w').write(t)
    fn=P+k+'_cable_exit.part.txt'; t=open(fn).read()
    m=re.search(r'rect\(([\d.]+) mm, (3\d|\d+[\d.]*) mm, center: \[0, ([-\d.]+) mm\]\) \}\n  slots',t); w=float(m[1]); print(k,'slot',w); t=t.replace(m[0],m[0].replace(f'rect({m[1]} mm',f'rect({f(max(w,1.7))} mm'))
    if k=='s': t=t.replace('lip_bar = (rect(13.4 mm','lip_bar = (rect(12.2 mm')
    open(fn,'w').write(t)
def lboard():
    fn=P+'l_board.part.txt'; t=open(fn).read(); i=t.index('  // 12 power switches'); j=t.index('  // posts of the cover'); a=t.index('  color phases.end'); b=t.index('  frame seats')
    t=t[:i]+'  // Places and heights of the parts come straight from the board file. The 12 power chips are on the cover side\n'+re.sub(r'\n  color [^\n]*','',bodies('l',5.4,4))+'\n'+t[j:a]+'\n'.join(x for x in bodies('l',5.4,4).split('\n') if x.startswith('  color'))+'\n'+t[b:]
    t=t.replace('own FOC drive board, data in the parts list','own FOC drive board, KiCad file drive_L. Eight layers'); open(fn,'w').write(t)
    fn=P+'l_cover.part.txt'; t=open(fn).read(); t=t.replace('pad = extrude(pad_plan, 2.5 mm)','pad = extrude(pad_plan, 2.85 mm)'); open(fn,'w').write(t)
    fn=P+'l_heat_sheet.part.txt'; t=open(fn).read(); t=t.replace('xy(2.5 mm)','xy(2.85 mm)'); open(fn,'w').write(t)
    fn=P+'l_output_magnet.part.txt'; t=open(fn).read(); t=t.replace('multipole magnet ring 60 x 46 x 1.4','magnet ring 60 x 46 x 1.4, magnetised once across the diameter'); open(fn,'w').write(t)
    fn=P+'l_output_encoder.part.txt'; t=open(fn).read(); t=t.replace('magnetic encoder chip, 14 bit','6 x 6 x 0.8 board with an MA600A angle sensor, six strand wire'); open(fn,'w').write(t)
def screws():
    open(P+'low_screw.part.txt','w').write('''partdown 2
part "low head screw" {
  material "Alloy steel" (density: 0.00785 g/mm3)
  color "#53585f"
  bought
  designation "flat low head screw M{d} x {len}, head 0.8 mm high. No countersunk heads here"
  param d: length = 2.5 in 1.4..4 "thread diameter"
  param len: length = 5 in 2..20 "length"
  // The head sits flat on the board. A countersunk head would cut into the 48 V copper inside the board and cause a short
  sketch half on xz { half = polygon([[0, 0.8], [d * 0.92, 0.8], [d * 0.92, 0], [d / 2, 0], [d / 2, -len], [0, -len]]) }
  body = revolve(half, axis: y)
  socket = hole(body.top, at: [0, 0], d: d * 0.7, depth: 0.45)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
    for k in 'smfxl':
        fn=P+k+'_board.part.txt'; t=open(fn).read(); t=re.sub(r'(screws[_ab]* = hole\([^\n]*), countersink_d: [\d.]+ mm\)',r'\1)',t); assert 'countersink' not in t; open(fn,'w').write(t)
        fn=P+k+'_motor.asm.txt'; t=open(fn).read(); t=re.sub(r'(use board_screws[_ab]* = part\()"flat_screw.part"',r'\1"low_screw.part"',t); t=t.replace('use board_screws = part("l_flat_screw.part", copies: 4, len: 5 mm)','use board_screws = part("low_screw.part", copies: 4, d: 2.5 mm, len: 5 mm)'); assert t.count('low_screw.part')>0; open(fn,'w').write(t)
    fn=P+'l_board.part.txt'; t=open(fn).read(); t=t.replace('extrude(pcb_plan, 1.6 mm)','extrude(pcb_plan, 1.4 mm)').replace('22.6274 mm, 5.6 mm]','22.6274 mm, 5.4 mm]'); open(fn,'w').write(t)
    fn=P+'l_cover.part.txt'; t=open(fn).read(); t=t.replace('spin(circle(r: 3.1 mm, center: [22.6274 mm, 22.6274 mm]), count: 4)','spin(circle(r: 2.4 mm, center: [22.6274 mm, 22.6274 mm]), count: 4)'); assert 'r: 2.4 mm' in t; open(fn,'w').write(t)
for k in 'smfx': board_ring(k); front(k); sheet(k); sensor(k); scales(k); tabs(k)
lboard()
screws()
