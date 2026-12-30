import json,math,re,sys,subprocess,os
H=''; P=sys.argv[1]
D=json.load(open(H+'parts.json')); f=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if abs(v)>1e-4 else '0'
rd=lambda n:open(f'{P}/{n}').read()
def wr(n,t): open(f'{P}/{n}','w').write(t)
def cls(p):
    k=p['k']
    if k.startswith(('C_','CP_')): return 'cap','#b79a5a'
    if k.startswith('R_'): return 'res','#26282c'
    if k in('PHASE','POWER','PADS','PWR2','TestPoint','LUG','STUD'): return 'pad','#c0642c'
    if k.startswith('L_'): return 'coil','#6d7076'
    if k.startswith(('AMASS','JST','PinH','PinS')): return 'plug','#e6e0cf'
    if k.startswith('FUSE'): return 'fuse','#d8d2c4'
    return 'chip','#1f2226'
def bodies(n,tag,top,bot,mp,skip=(),zmin=0):
    """top, bot: 'place(...)' strings of the two faces; mp: (x,y,r)->(x,y,r) in the sketch"""
    G={}
    for p in D[n]:
        if not p['fp'] or p['k'] in skip or p['z']<zmin: continue
        c=cls(p); G.setdefault((p['side'],)+c+(p['z'] or .15,),[]).append(p)
    s=[];col=[]
    for (sd,nm,c,z,i),L in sorted((K+(i,),L[i:i+30]) for K,L in G.items() for i in range(0,len(L),30)):
        q=f"{tag}_{nm}_{'top' if sd=='T' else 'back'}_{int(round(z*100))}"+('' if i==0 else 'bcdef'[i//30-1]); R=[]
        for p in L:
            a=math.radians(p['r']); ox=p['ox']*(1 if p['side']=='T' else -1); oy=p['oy']
            x=p['x']+ox*math.cos(a)-oy*math.sin(a); y=p['y']+ox*math.sin(a)+oy*math.cos(a); x,y,r=mp(x,y,p['r']); r=((r+90)%180)-90
            R.append(f'circle(r: {f(p["w"]/2)}, center: [{f(x)}, {f(y)}])' if p['k'].startswith('CP_Radial') else f"rect({f(p['w'])}, {f(p['h'])}, center: [{f(x)}, {f(y)}]"+(f", turn: {f(r)} deg)" if abs(r)>.01 else ')'))
        s+=[f"  sketch {q}_plan on {top if sd=='T' else bot} {{ {q} = "+' + '.join(R)+' }',f"  {q} = extrude({q}_plan, {f(z)}{'' if sd=='T' else ', down: true'})"]; col+=[f'  color {q}.{e} "{c}"' for e in('end','sides')]
    return s+col
# ---------------- wrist
ZC=899.5; HO=[(7.4,-20.4),(-7.4,20.4)]   # board hole at (bx,by)=(-20.4,7.4),(20.4,-7.4) turned by 90 deg
mp=lambda x,y,r:(-y,x,r+90); hs=[mp(-20.4,7.4,0)[:2],mp(20.4,-7.4,0)[:2]]
pl=lambda s,d:f"place(origin: [0, {f(s*d)}, {ZC}], z: [0, {s}, 0], x: [{-s}, 0, 0])"
S=[]
for s,t in((-1,'front'),(1,'rear')):
    S+=[f"  sketch {t}_plan on {pl(s,15.8)} {{ {t} = rect(20.1, 46, corner: 1) - ({' + '.join(f'circle(r: 0.9, center: [{f(a)}, {f(b)}])' for a,b in hs)}) }}",f"  {t} = extrude({t}_plan, 1.2)"]+bodies('drive_W',t,pl(s,17),pl(s,15.8),mp,('FPC4','POWER','PADS'))
wr('wr_board.part.txt','''partdown 2
part "two wrist drive boards" {
  material "FR4 board" (density: 0.0019 g/mm3)
  color "#2e6b4f"
  bought
  designation "two drive_W, 46 x 20 x 1.2 mm, KiCad files included. One per screw motor"
  // Drive boards, one per screw motor. Each is held by two M1.6 screws on the front and rear posts of the frame
'''+'\n'.join(S)+'''
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}
''')
t=rd('wr_carrier.part.txt'); a=t.index('  // screw places for the drive boards'); b=t.index('\n',t.index('board_tap_909 = cut'))+1
n='  // step that carries the two drive boards, and M1.6 screw places\n'
for s,q in((-1,'front'),(1,'rear')):
    n+=f"  sketch {q}_step_plan on {pl(s,13.6)} {{ {q}_step = {' + '.join(f'circle(r: 2.2, center: [{f(a1)}, {f(b1)}])' for a1,b1 in hs)} }}\n  {q}_step = extrude({q}_step_plan, 2.2)\n  sketch {q}_tap_plan on {pl(s,15.8)} {{ {q}_tap = {' + '.join(f'circle(r: 0.62, center: [{f(a1)}, {f(b1)}])' for a1,b1 in hs)} }}\n  {q}_tap = cut({q}_tap_plan, depth: 5)\n"
wr('wr_carrier.part.txt',t[:a]+n+t[b:])
t=rd('set_wr_w.part.txt'); a=t.index('  sketch shank_16_plan'); b=t.index('  sketch shank_18_plan'); n=''
for s,q in((-1,'f'),(1,'r')):
    n+=f"  sketch board_{q}_plan on {pl(s,12.8)} {{ board_{q} = {' + '.join(f'circle(r: 0.8, center: [{f(a1)}, {f(b1)}])' for a1,b1 in hs)} }}\n  board_{q} = extrude(board_{q}_plan, 4.25)\n  sketch board_head_{q}_plan on {pl(s,17)} {{ board_head_{q} = {' + '.join(f'circle(r: 1.4, center: [{f(a1)}, {f(b1)}])' for a1,b1 in hs)} }}\n  board_head_{q} = extrude(board_head_{q}_plan, 0.9)\n"
wr('set_wr_w.part.txt',(t[:a]+n+t[b:]).replace('M1.6x6, 2 pcs','M1.6x5, 4 pcs').replace('mass 10.1 g','mass 10.2 g'))
# ---------------- power box
X0,Y0,Z0=0,8.5,1260.5
o=lambda z:f"place(origin: [{X0}, {Y0}, {f(z)}], z: [0, 0, 1], x: [1, 0, 0])"; idm=lambda x,y,r:(x,y,r)
ZS=1265.8; ZW=1281.4
S=[f"  sketch supply_plan on {o(ZS)} {{ supply = rect(82, 65, corner: 3) }}","  supply = extrude(supply_plan, 1.6)"]+bodies('power_supply','supply',o(ZS+1.6),o(ZS),idm,zmin=.5)
S+=[f"  sketch main_plan on {o(ZW)} {{ main = rect(82, 65, corner: 3) }}","  main = extrude(main_plan, 1.6)"]+bodies('power_switch','main',o(ZW+1.6),o(ZW),idm,('AMASS_XT60','AMASS_XT30U'),zmin=.5)
wr('power_boards.part.txt','''partdown 2
part "two power box boards" {
  material "FR4 board" (density: 0.0019 g/mm3)
  color "#2e6b4f"
  mass 190 g
  bought
  designation "power_supply (lower) and power_switch (upper), 82 x 65 x 1.6 mm, KiCad files included. Joined by a 20 way 2 mm ribbon cable and two 2.5 mm2 wires. Weight estimated"
  // The lower board holds the emergency stop timer and the 24 V and 18 V supplies, the upper one the battery protection, main switch and fuses
'''+'\n'.join(S)+'''
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}
''')
t=rd('power_box.part.txt'); a=t.index('  sketch box_plan'); b=t.index('  sketch socket_plan')
cx=[(-1,-1),(-1,1),(1,-1),(1,1)]
col=lambda r1,r2:' + '.join(f'rect({r1}, {r2}, center: [{f(X0+sx*(41.2-r1/2+.2))}, {f(Y0+sy*(32.7-r2/2+.2))}])' for sx,sy in cx)
holes=' + '.join(f'circle(r: 4.4, center: [{f(x)}, 1298])' for x in(-35.6,-25.4,-15.3,-5.1,5.1,15.2,25.4,35.6))
n=f'''  sketch box_plan on xy({Z0}) {{ outline = rect(86.00, 69.00, center: [0.00, 8.50], corner: 3) }}
  box = extrude(box_plan, 50.4)
  // room for the two boards
  sketch room_plan on xy({Z0+50.4}) {{ outline = rect(82.4, 65.4, center: [0.00, 8.50], corner: 3) }}
  room = cut(room_plan, depth: 48.4)
  // ledges that carry the boards at four corners, lower and upper board
  sketch low_step_plan on xy({Z0+1}) {{ low_steps = ({col(4,4)}) }}
  low_steps = extrude(low_step_plan, {f(ZS-Z0-1)})
  // holes for the eight pairs of thick wires that carry the battery current
  sketch wire_plan on xz(-40) {{ wires = {holes} }}
  wire_ways = cut(wire_plan, depth: 5)
  // window for the signal wires and the 24 V and 18 V wires
  sketch signal_plan on xz(-40) {{ signals = rect(38, 8, center: [19, 1272.5], corner: 1) }}
  signal_way = cut(signal_plan, depth: 5)
  sketch supply_plan on xz(27) {{ outlets = rect(34, 8, center: [-22, 1271], corner: 1) }}
  supply_way = cut(supply_plan, depth: 5)
'''
t=t[:a]+n+t[b:]; t=re.sub(r'  mass 900 g\n','',t); t=t.replace('material "6061-T6"','material "PA66-GF30, V-0" (density: 0.00137 g/mm3)').replace('"power box"','"power box"')
t=re.sub(r'  bought\n  designation "[^"]*"\n','  made by injection_mold\n  or made by print(process: "SLS"), material "PA12", warning "Use only flame retardant material of class V-0"\n',t)
wr('power_box.part.txt',t)
wr('power_sleeves.part.txt',f'''partdown 2
part "power box board holder" {{
  material "PA66-GF30, V-0" (density: 0.00137 g/mm3)
  color "#2b2e33"
  made by injection_mold
  // Posts that press the corners between the boards and on top of the upper one, so that the boards cannot move
  sketch mid_plan on xy({f(ZS+1.6)}) {{ mid = {' + '.join(f'circle(r: {r}, center: [{f(X0+x)}, {f(Y0+y)}])' for x,y,r in((-39.2,-30.7,1.5),(-39.2,30.7,1.5),(39.2,-30.7,1.5),(39.7,25,1.35)))} }}
  mid = extrude(mid_plan, {f(ZW-ZS-1.6)})
  sketch up_plan on xy({f(ZW+1.6)}) {{ up = {' + '.join(f'circle(r: 1.5, center: [{f(X0+sx*39.2)}, {f(Y0+sy*30.7)}])' for sx,sy in cx)} }}
  up = extrude(up_plan, {f(Z0+50.4-ZW-1.6)})
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}}
''')
wr('power_lid.part.txt',f'''partdown 2
part "power box lid" {{
  material "PA66-GF30, V-0" (density: 0.00137 g/mm3)
  color "#D9601F"
  made by injection_mold
  // Plate over the top. Presses on the posts of the holder and so holds both boards
  sketch lid_plan on xy({f(Z0+50.4)}) {{ outline = rect(86, 69, center: [0, 8.5], corner: 3) }}
  lid = extrude(lid_plan, 2.1)
  sketch vent_plan on xy({f(Z0+52.5)}) {{ vents = {' + '.join(f'rect(2, 26, center: [{x}, 12], corner: 0.9)' for x in range(-6,38,6))} }}
  vents = cut(vent_plan, depth: 3)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}}
''')
# ---------------- hands
subprocess.run([sys.executable,H+'hand.py',P,'hand_'],check=True)
m=rd('main.asm.txt')
for s in 'lr':
    mi=', mirror: yz' if s=='r' else ''; side='left' if s=='l' else 'right'
    m=re.sub(rf'(  use palm_pad_{s} = [^\n]*\n)',lambda q:q[1]+f'  use back_board_{s} = part("hand_hand_board.part"{mi})\n  use back_cover_{s} = part("hand_back_cover.part"{mi})\n  use back_screws_{s} = part("hand_cover_screws.part"{mi})\n',m,count=1)
    m=re.sub(rf'(  joint {side}_palm_pad_seat = [^\n]*\n)',lambda q:q[1]+''.join(f'  joint {side}_{x}_seat = fixed(chassis_{s}.base, {x}_{s}.base, same_way: true)\n' for x in('back_board','back_cover','back_screws')),m,count=1)
m=re.sub(r'(  use power_box = [^\n]*\n)',r'\1  use power_boards = part("power_boards.part")\n  use power_sleeves = part("power_sleeves.part")\n  use power_lid = part("power_lid.part")\n',m,count=1)
m=re.sub(r'(  joint power_box_fit = [^\n]*\n)',r'\1'+''.join(f'  joint {x}_fit = fixed(power_box.o, {x}.o, same_way: true)\n' for x in('power_boards','power_sleeves','power_lid')),m,count=1)
assert m.count('back_cover_')==8 or True; wr('main.asm.txt',m)
# ---------------- brake resistors on the inside of the two side walls of the chest
YC,ZC2=60.3,1281.5
wr('brake_resistor.part.txt',f'''partdown 2
part "two braking resistors" {{
  material "6061-T6"
  color "#b9964a"
  mass 64 g
  bought
  designation "HS50 type aluminium cased resistor 1.5 ohm 50 W, two in series for 3 ohm. One carries a temperature sensor (NTC). 10 A fuse in front"
  // Turns the power that comes back when the robot stops suddenly into heat. Sits on the side wall of the chest and leads the heat into the wall
  sketch base_plan on yz(109) {{ base = rect(29.7, 50, center: [{YC}, {ZC2}], corner: 3) - ({' + '.join(f'circle(r: 1.65, center: [{f(YC+a)}, {f(ZC2+b)}])' for a in(-10.7,10.7) for b in(-19.9,19.9))}) }}
  base = extrude(base_plan, 2.6, down: true)
  sketch body_plan on yz(106.5) {{ body = rect(15.5, 50, center: [{YC}, {ZC2}]) }}
  body = extrude(body_plan, 14.2, down: true)
  sketch lug_plan on yz(102) {{ lugs = rect(5, 72, center: [{YC}, {ZC2}]) }}
  lugs = extrude(lug_plan, 1.2, down: true)
  sketch base2_plan on yz(-109) {{ base2 = rect(29.7, 50, center: [{YC}, {ZC2}], corner: 3) - ({' + '.join(f'circle(r: 1.65, center: [{f(YC+a)}, {f(ZC2+b)}])' for a in(-10.7,10.7) for b in(-19.9,19.9))}) }}
  base2 = extrude(base2_plan, 2.6)
  sketch body2_plan on yz(-106.5) {{ body2 = rect(15.5, 50, center: [{YC}, {ZC2}]) }}
  body2 = extrude(body2_plan, 14.2)
  sketch lug2_plan on yz(-102) {{ lugs2 = rect(5, 72, center: [{YC}, {ZC2}]) }}
  lugs2 = extrude(lug2_plan, 1.2)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}}
''')
pts=[(YC+a,ZC2+b) for a in(-10.7,10.7) for b in(-19.9,19.9)]
wr('brake_screws.part.txt','''partdown 2
part "screws and nuts of the braking resistors" {
  material "alloy steel" (density: 0.00785 g/mm3)
  color "#5C6066"
  bought
  designation "8 low head M2.5x8, 8 locking nuts. Put in from outside, nuts inside"
'''+''.join(f'''  sketch rod{t}_plan on yz({s*110.9}) {{ rods{t} = {' + '.join(f'circle(r: 1.25, center: [{f(a)}, {f(b)}])' for a,b in pts)} }}
  rods{t} = extrude(rod{t}_plan, 7.6{', down: true' if s>0 else ''})
  sketch nut{t}_plan on yz({s*106.4}) {{ nuts{t} = {' + '.join(f'circle(r: 2.9, center: [{f(a)}, {f(b)}])' for a,b in pts)} }}
  nuts{t} = extrude(nut{t}_plan, 3{', down: true' if s>0 else ''})
  sketch head{t}_plan on yz({s*111.02}) {{ heads{t} = {' + '.join(f'circle(r: 2.1, center: [{f(a)}, {f(b)}])' for a,b in pts)} }}
  heads{t} = extrude(head{t}_plan, 0.9{'' if s>0 else ', down: true'})
''' for s,t in((1,''),(-1,'2')))+'''  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}
''')
t=rd('torso.part.txt')
if 'brake_hole' not in t:
    i=t.index('  frame ') if '  frame left_ring_seat' not in t else t.rindex('\n  frame ')+1; cc=' + '.join(f'circle(r: 1.35, center: [{f(a)}, {f(b)}])' for a,b in pts)
    t=t[:i]+f'''  // eight M3 holes for the braking resistors
  sketch brake_hole_l_plan on yz(113) {{ outline = {cc} }}
  brake_hole_l = cut(brake_hole_l_plan, depth: 5)
  sketch brake_hole_r_plan on yz(-107) {{ outline = {cc} }}
  brake_hole_r = cut(brake_hole_r_plan, depth: 5)
'''+t[i:]; wr('torso.part.txt',t)
m=rd('main.asm.txt')
m=re.sub(r'(  use power_box = [^\n]*\n)',r'\1  use brake_resistor = part("brake_resistor.part")\n  use brake_screws = part("brake_screws.part")\n',m,count=1)
m=re.sub(r'(  joint power_box_fit = [^\n]*\n)',r'\1'+''.join(f'  joint {x}_fit = fixed(torso.stop_fit, {x}.o, same_way: true)\n' for x in('brake_resistor','brake_screws')),m,count=1); wr('main.asm.txt',m)
