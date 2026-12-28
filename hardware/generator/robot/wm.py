"""size W motor, all inside parts. python3 wm.py -> WORK/cad-w/project"""
import sys,os,math,shutil
sys.argv=['x','mini']; exec(open('WORK/cadgen/mk8.py').read().split("# ------------------------------------------------ ring that carries XS")[0])
DST='WORK/cad-w/project/'; os.makedirs(DST,exist_ok=True)
OF='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])'
BG=lambda d:f'\n  bought\n  designation "{d}"'
ST2='material "100Cr6 bearing steel" (density: 0.00781 g/mm3, modulus: 205000 MPa, yield: 1700 MPa)\n  color "#B9BEC4"'
PRT=[]
def pt(n,title,head,body,j='fixed',fr=OF): part(n,title,head,str(body),fr); PRT.append((n,j))
pt('w_housing','W 하우징','material "7075-T6"\n  color "#5E6368"\n  made by turn then machine then coat',B().note('바닥에 베어링, 위에 고정자가 들어가는 한 덩어리 통. 바깥 지름 25 mm').ex('tube',0,46.4,C(12.5)).cut('bore_floor',0,3.5,C(8)).cut('bore_bearing',3.5,13.6,C(10.5)).cut('bore_ring',13.55,15.4,C(11)).cut('bore_stator',15.35,46.4,C(11.5)).cut('mount',0,3.5,' + '.join(C(1.05,q*7.071,t*7.071) for q in(1,-1) for t in(1,-1))))
def brg(n,t,ri,ro,z0,w,des,nb,g):
    m=(ri+ro)/2; d=(ro-ri)*.5
    pt(n,t,ST2+f'\n  mass {g} g'+BG(des),f'''  sketch section on xz {{
    ring_in = rect({f((ro-ri)*.32)}, {f(w)}, center: [{f(ri+(ro-ri)*.16)}, {f(z0+w/2)}])
    ring_out = rect({f((ro-ri)*.32)}, {f(w)}, center: [{f(ro-(ro-ri)*.16)}, {f(z0+w/2)}])
    race = circle(r: {f(d/2+.05)}, center: [{f(m)}, {f(z0+w/2)}])
    outline = ring_in + ring_out - race
  }}
  rings = revolve(section, axis: y)
  sketch cage_plan on xy({f(z0+w/2-.4)}) {{ outline = spin(circle(r: {f(d/2)}, center: [{f(m)}, 0]), count: {nb}) + (circle(r: {f(m+.3)}) - circle(r: {f(m-.3)})) }}
  balls = extrude(cage_plan, .8)'''.replace(', .8)',', 0.8)'))
brg('w_bearing_a','W 스러스트 베어링 1',6,10.5,3.5,5,'71801 (12 x 21 x 5), 각접촉 25도, 짝',16,6)
brg('w_bearing_b','W 스러스트 베어링 2',6,10.5,8.5,5,'71801 (12 x 21 x 5), 각접촉 25도, 짝',16,6)
brg('w_bearing_top','W 위 베어링',5,7.5,45.6,3,'6700 (10 x 15 x 3)',18,1.4)
pt('w_ring','W 베어링 누름 고리',ST+'\n  made by turn',B().note('바깥 고리 두 개를 바닥에 눌러 잡습니다. 자석이 지나갈 수 있는 구멍').ex('ring',13.55,15.3,C(10.95)+' - '+C(7.25)).cut('wrench',13.5,15.4,ring(.6,9.4,0,4)))
r=B().note('볼 너트와 회전자 축이 강철 한 덩어리. 가운데가 뚫려 나사봉이 지나갑니다')
r.ex('seat',1.0,13.5,C(6)).ex('shoulder',13.5,15.2,C(6.75)).ex('hub',15.1,50,C(5)).cut('wiper_bore',1,3.6,C(3.15)).cut('nut_bore',3.5,12.6,C(3.06)).cut('free_bore',12.5,50,C(3.45))
r.note('rough: 나선 홈은 고리 홈 네 줄로 그렸습니다').raw('  sketch groove_plan on xz { outline = '+' + '.join(f'circle(r: 0.43, center: [3.1, {f(5.5+k)}])' for k in range(4))+' }\n  grooves = cut(groove_plan, axis: y)')
r.pl('return_a',(-7,0,5),(1,0,0),(0,1,0),4.4,C(.55),True).pl('return_b',(-7,0,8.9),(1,0,0),(0,1,0),4.4,C(.55),True)
pt('w_rotor','W 회전자 축과 볼 너트','material "100Cr6 bearing steel" (density: 0.00781 g/mm3, modulus: 205000 MPa, yield: 1700 MPa)\n  color "#9aa0a8"\n  made by turn then heat_treat then grind',r,'rotor')
pt('w_balls','W 나사 볼',ST2+'\n  mass 0.2 g'+BG('G10 볼 0.8 mm, 약 80개'),B().note('rough: 볼 한 바퀴를 23개씩 네 줄로 그렸습니다').raw('\n'.join(f'  sketch row_{k}_plan on xy({f(5.5+k-.28)}) {{ outline = spin(circle(r: 0.38, center: [3.1, 0]), count: 23) }}\n  row_{k} = extrude(row_{k}_plan, 0.56)' for k in range(4))),'rotor')
pt('w_locknut','W 베어링 잠금 너트',ST+'\n  made by turn',B().ex('nut',.95,3.35,C(7.55)+' - '+C(5.98)).cut('slots',.9,2.2,R(-8,8,-.8,.8)+' + '+R(-.8,.8,-8,8)),'rotor')
pt('w_wiper','W 먼지막이','material "PTFE" (density: 0.0022 g/mm3)\n  color "#E8E8E4"\n  made by turn',B().ex('ring',.05,.75,C(7.9)+' - '+C(3.02)))
pt('w_magnets','W 자석 10개','material "NdFeB N42SH" (density: 0.0075 g/mm3)\n  color "#d5d8dc"'+BG('NdFeB N42SH 25 x 3.6 x 2 mm, 곡면, 10개'),'''  // N극과 S극을 번갈아 붙입니다
  sketch magnet_plan on xy(18) {
    band = circle(r: 7) - circle(r: 5.02)
    bar = rect(4, 3.6, center: [6.2, 0])
    outline = spin(bar, count: 10) & band
  }
  magnets = extrude(magnet_plan, 25)''','rotor')
from w_final import u
tw=u['tw']; Ri=7.4
pt('w_stator','W 고정자 철심 12슬롯','material "Silicon steel 0.2 mm" (density: 0.0076 g/mm3)\n  color "#7f858d"\n  made by stamp then "laminate stacking"\n  or made by laser then glue, material "Silicon steel 0.2 mm" (density: 0.0076 g/mm3)',f'''  // 0.2 mm 규소강판 120장을 쌓은 철심
  sketch lam_plan on xy(18.5) {{
    yoke = circle(r: 11.48) - circle(r: 10.6)
    tooth = rect(3.2, {f(tw)}, center: [9.4, 0])
    face = circle(r: 8.05) - circle(r: {Ri})
    shoe = rect(1.6, 3.3, center: [7.7, 0])
    outline = yoke + spin(tooth, count: 12) + (spin(shoe, count: 12) & face)
  }}
  core = extrude(lam_plan, 24)''')
a0=math.tan(math.radians(15)); 
def cp(rr,ins=.12): return rr*a0-ins
pt('w_coils','W 권선','material "Copper winding, class 200 wire" (density: 0.00896 g/mm3)\n  color "#c0642c"\n  mass 13.5 g\n  made by "coil winding"\n  or made by "hairpin forming" then weld',f'''  // 이마다 0.33 mm 선을 21번 감은 코일 12개. 위아래로 나온 부분까지 29 mm
  sketch coil_plan on xy(15.9) {{
    coil = polygon([[8.2, {f(-cp(8.2))}], [10.22, {f(-cp(10.22))}], [10.22, {f(cp(10.22))}], [8.2, {f(cp(8.2))}]], corner: 0.3)
    outline = spin(coil, count: 12)
  }}
  winding = extrude(coil_plan, 29.2)
  sketch tooth_plan on xy(43.0) {{ teeth = spin(rect(3.4, {f(tw+.3)}, center: [9.4, 0]), count: 12) }}
  tooth_room = cut(tooth_plan, depth: 25)
  sketch bead_plan on winding.end {{ beads = turn(rect(1.0, 1.7, center: [9.3, 0]), 0 deg) + turn(rect(1.0, 1.7, center: [9.3, 0]), 60 deg) + turn(rect(1.0, 1.7, center: [9.3, 0]), 120 deg) + turn(rect(1.0, 1.7, center: [9.3, 0]), 210 deg) }}
  beads = cut(bead_plan, depth: 0.6)''')
pt('w_beads','W 권선 온도 센서','material "Glass and epoxy" (density: 0.0022 g/mm3)\n  color "#d8b04a"'+BG('PTC 130 C 3개 직렬, PT1000 1개'),B().ex('bead',44.55,45.05,' + '.join(f'turn(rect(0.9, 1.6, center: [9.3, 0]), {a} deg)' for a in(0,60,120,210))))
pt('w_cap','W 위 뚜껑','material "7075-T6"\n  color "#5E6368"\n  made by turn then machine then coat',B().note('위 베어링과 센서 기판을 잡습니다. 하우징에 가는 나사로 조여 끼웁니다').ex('rim',46.45,50.9,C(12.5)).ex('spigot',45.35,46.5,C(11.45)).cut('bearing_seat',45.35,48.6,C(7.5)).cut('hub_way',48.5,51,C(6.7)).cut('board_room',48.75,51,C(11.6)).cut('wire_way',45.3,49,R(-1.5,4.5,-11.2,-9)).pl('plug_way',(2.95,-11,46.4),(0,0,1),(.966,.259,0),4.6,R(-2.4,2.4,-1.8,1.8),True) if 0 else B().note('위 베어링과 센서 기판을 잡습니다. 하우징에 가는 나사로 조여 끼웁니다').ex('rim',46.45,50.9,C(12.5)).ex('spigot',45.35,46.5,C(11.45)).cut('bearing_seat',45.35,48.6,C(7.5)).cut('hub_way',48.5,51,C(6.7)).cut('board_room',48.75,51,C(11.6)).cut('wire_way',45.3,49,ring(.9,9.3,30,3)).cut('plug_way',49.7,51,R(-1,6.6,-14,-9)))
pt('w_enc_magnet','W 각도 자석 고리','material "Ferrite ring magnet" (density: 0.0049 g/mm3)\n  color "#33363a"'+BG('링 자석 10 x 12.8 x 1.2, 2극'),B().ex('ring',48.75,49.95,C(6.4)+' - '+C(5.02)),'rotor')
r=B().note('회전 각도를 읽는 고리 모양 기판').ex('pcb',48.8,49.6,C(11.4)+' - '+C(6.95)).ex('chip',49.55,50.4,R(7.4,10.4,-1.5,1.5)).ex('pads',49.55,50.0,ring(.8,9.3,30,3))
pt('w_board','W 각도 센서 기판','material "FR4 board" (density: 0.0019 g/mm3)\n  color "#2e6b4f"'+BG('W 맞춤 각도 센서 기판, 자석 옆에서 읽는 14비트 칩'),r)
pt('w_plug','W 전선 출구','material "PA66-GF30, V-0" (density: 0.00137 g/mm3)\n  color "#2b2e33"\n  made by injection_mold\n  or made by print(process: "SLS"), material "PA12"',B().pl('plug',(2.95,-11,49.75),(0,0,1),(.966,.259,0),1.1,R(-2.8,2.8,-3.6,-.2)))
pt('w_lid','W 덮개','material "PA66-GF30, V-0" (density: 0.00137 g/mm3)\n  color "#2b2e33"\n  made by injection_mold\n  or made by print(process: "SLS"), material "PA12"',B().ex('lid',50.95,51.5,C(12.4)+' - '+C(0.8)))
P['w_screw.part']=P.get('w_screw.part') or ''
src=open('WORK/cad-wr/project/w_screw.part.txt').read(); k=src.index('  frame o ='); P['w_screw.part']=src[:k]+'  // rough: 나선 홈은 1 mm 간격 고리 홈으로 그렸습니다\n  sketch groove_plan on xz { outline = '+' + '.join(f'circle(r: 0.42, center: [3.1, {f(31.73+q)}])' for q in range(-17,19))+' }\n  grooves = cut(groove_plan, axis: y)\n'+src[k:]
def write(at=0):
    a=['partdown 2','assembly "손목 모터 W, 가운데 뚫린 형" {']+[f'  use {n} = part("{n}.part")' for n,_ in PRT]+['  use w_screw = part("w_screw.part")']
    a+=['  // 회전자가 1바퀴 돌면 나사봉이 1 mm 움직입니다. 나사봉은 돌지 않습니다','  joint stroke = prismatic(w_housing.o, w_screw.o, same_way: true, limit: -11.5..12, at: %g, offset_a: place(origin: [0, 0, -26.23], z: [0, 0, 1], x: [0, 1, 0]))'%at,
        '  joint spin = revolute(w_housing.o, w_rotor.o, same_way: true, follows: stroke, ratio: 360, at: %g deg)'%(at*360)]
    for n,j in PRT:
        if n in('w_housing','w_rotor'): continue
        a.append(f'  joint {n}_fit = fixed({"w_rotor" if j=="rotor" else "w_housing"}.o, {n}.o, same_way: true)')
    open(DST+'main.asm.txt','w').write('\n'.join(a)+'\n}\n')
    for n,_ in PRT+[('w_screw',0)]: open(DST+n+'.part.txt','w').write(P[n+'.part'])
    shutil.copy('WORK/cad-4dd6/project/manifest.txt',DST+'manifest.txt')
write()
