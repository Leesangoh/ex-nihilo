"""묶음 B: 모터 W 끝 멈춤, 볼 되돌림 길, 베어링 배열"""
import re
W='WORK/cad-w/project/'; R='WORK/cad-5931/project/'; W0='WORK/cad-w-before-safety/project/'; R0=R
def g(p):return open(p+'.part.txt').read()
def w(p,t):open(p+'.part.txt','w').write(t)
def r(t,a,b,n=1):
    assert t.count(a)>=1,(a,t[:60]); return t.replace(a,b)
def add(t,s):
    i=t.index('  frame o ='); return t[:i]+s+t[i:]
# --- 모터 W
t=g(W0+'w_housing')
t=add(t,'''  // why: 바닥의 턱에 강철 멈춤판이 걸립니다. 피스톤이 끝까지 올라오면 돌지 않는 하우징이 먼저 받습니다
  sketch stop_seat_plan on xy(1.4) { outline = circle(r: 8.45, center: [0, 0]) }
  stop_seat = cut(stop_seat_plan, depth: 1.4)
''')
w(W+'w_housing',t)
t=g(W0+'w_locknut')
t=r(r(t,'xy(0.95)','xy(1.6)'),'extrude(nut_plan, 2.4)','extrude(nut_plan, 1.75)')
t=r(r(t,'xy(2.2)','xy(2.5)'),'depth: 1.3','depth: 0.9')
t=r(t,'  made by turn\n','  made by turn\n  // 두 베어링의 안쪽 고리를 조여 예압 100 N을 만듭니다. 조인 뒤 나사 풀림 방지제로 굳힙니다\n')
w(W+'w_locknut',t)
w(W+'w_stop','''partdown 2
part "W 위 멈춤판" {
  material "100Cr6 bearing steel" (density: 0.00781 g/mm3, modulus: 205000 MPa, yield: 1700 MPa)
  color "#7C828A"
  made by turn then heat_treat then grind
  // 하우징 턱과 손목 틀 사이에 끼는 단단한 판. 고무 링이 아래쪽에 붙습니다
  sketch plate_plan on xy(0) { outline = circle(r: 8.4, center: [0, 0]) - circle(r: 3.2, center: [0, 0]) }
  plate = extrude(plate_plan, 1.4)
  // 바깥 테두리만 하우징 턱에 닿게 윗면을 안쪽으로 0.06 mm 비스듬히 낮춥니다. 아래에는 고무가 앉는 얕은 자리
  sketch relief_plan on xz { half = polygon([[8, 1.4], [3, 1.34], [3, 1.5], [8, 1.5]]) }
  relief = cut(relief_plan, axis: y)
  sketch pad_seat_plan on xy(0.1) { outline = circle(r: 5.95, center: [0, 0]) - circle(r: 3.6, center: [0, 0]) }
  pad_seat = cut(pad_seat_plan, depth: 0.1)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
w(W+'w_stop_pad','''partdown 2
part "W 위 멈춤 고무" {
  material "polyurethane 90A" (density: 0.0012 g/mm3)
  color "#D9822B"
  made by mold then glue
  // 피스톤이 허용 범위를 0.3 mm 넘으면 닿습니다. 눌릴 때 옆으로 퍼질 자리를 남겼습니다
  sketch pad_plan on xy(-2.45) { outline = circle(r: 5.9, center: [0, 0]) - circle(r: 3.6, center: [0, 0]) }
  pad = extrude(pad_plan, 2.53)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
t=g(W0+'w_wiper')
t=r(r(r(t,'xy(0.05)','xy(-1.05)'),'r: 7.9','r: 3.55'),'extrude(ring_plan, 0.7)','extrude(ring_plan, 1)')
w(W+'w_wiper',t)
t=g(W0+'w_rotor')
t=r(r(t,'sketch seat_plan on xy(1)','sketch seat_plan on xy(1.6)'),'extrude(seat_plan, 12.5)','extrude(seat_plan, 11.9)')
t=r(t,'extrude(shoulder_plan, 1.7)','extrude(shoulder_plan, 1.7)')
t=r(t,'depth: 2.6)','depth: 2)')
t=r(t,'  // rough: 나선 홈은 고리 홈 네 줄로 그렸습니다','''  // rough: 나선 홈은 고리 홈 네 줄로 그렸습니다. 실제 홈은 피치 1 mm, 오른나사, 고딕 아치, 볼 지름 0.8 mm''')
t=add(t,'''  // why: 볼이 돌아가는 길. 가로 구멍 두 개를 축과 나란한 구멍이 이어 줍니다. 가로 구멍 바깥쪽은 돌림 핀이, 세로 구멍 입구는 마개가 막습니다
  sketch return_way_plan on xy(1.6) { outline = circle(r: 0.5, center: [-4.55, 0]) }
  return_way = cut(return_way_plan, depth: 7.75, down: true)
''') if False else add(t,'''  // why: 볼이 돌아가는 길. 가로 구멍 두 개를 축과 나란한 구멍이 이어 줍니다. 가로 구멍 바깥쪽은 돌림 핀이, 세로 구멍 입구는 마개가 막습니다
  sketch return_way_plan on place(origin: [-4.55, 0, 9.35], z: [0, 0, 1], x: [1, 0, 0]) { outline = circle(r: 0.5, center: [0, 0]) }
  return_way = cut(return_way_plan, depth: 7.75)
''')
w(W+'w_rotor',t)
w(W+'w_return','''partdown 2
part "W 볼 돌림 핀과 마개" {
  material "100Cr6 bearing steel" (density: 0.00781 g/mm3, modulus: 205000 MPa, yield: 1700 MPa)
  color "#6E7A86"
  made by machine then heat_treat
  // 가로 구멍의 바깥쪽을 막고 볼을 세로 구멍으로 돌려보내는 핀 두 개, 세로 구멍 입구의 마개 하나
  // rough: 핀 안쪽 끝의 둥근 홈(반지름 0.45 mm)과 홈에서 볼을 들어 올리는 혀는 그리지 않았습니다
  sketch pin_a_plan on place(origin: [-5.95, 0, 5], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 0.54, center: [0, 0]) }
  pin_a = extrude(pin_a_plan, 0.85)
  sketch pin_b_plan on place(origin: [-5.95, 0, 8.9], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 0.54, center: [0, 0]) }
  pin_b = extrude(pin_b_plan, 0.85)
  sketch plug_plan on xy(1.65) { outline = circle(r: 0.49, center: [-4.55, 0]) }
  plug = extrude(plug_plan, 2.75)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
t=g(W0+'w_balls')
t=r(t,'G10 볼 0.8 mm, 약 80개','G10 볼 0.8 mm, 100개 (나사 홈 약 95개, 되돌림 길 약 5개, 빈 틈 1개에서 2개 남김)')
w(W+'w_balls',t)
for x,tag in(('a','아래'),('b','위')):
    t=g(W0+'w_bearing_'+x)
    t=r(t,'71801 (12 x 21 x 5), 각접촉 25도, 짝','71801 ACD/P4 DB (12 x 21 x 5), 접촉각 25도, 등을 맞댄 한 쌍, 예압 100 N, %s쪽'%tag)
    t=r(t,'  bought\n','  bought\n  // why: 등을 맞댄 배열이라 힘 선이 바깥으로 벌어져 위아래 힘과 기우는 힘을 함께 받습니다. 안쪽 고리를 잠금 너트로 조이면 예압이 걸립니다\n')
    w(W+'w_bearing_'+x,t)
a=open(W0+'main.asm.txt').read()
if 'w_stop =' not in a:
    a=r(a,'  use w_wiper = part("w_wiper.part")\n','  use w_wiper = part("w_wiper.part")\n  use w_stop = part("w_stop.part")\n  use w_stop_pad = part("w_stop_pad.part")\n  use w_return = part("w_return.part")\n')
    a=r(a,'  joint w_wiper_fit','  joint w_stop_fit = fixed(w_housing.o, w_stop.o, same_way: true)\n  joint w_stop_pad_fit = fixed(w_stop.o, w_stop_pad.o, same_way: true)\n  joint w_return_fit = fixed(w_rotor.o, w_return.o, same_way: true)\n  joint w_wiper_fit')
open(W+'main.asm.txt','w').write(a)
# --- 로봇 쪽
B='WORK/cad-5931-before-safety/project/'
t=g(B+'wr_piston')
t=r(r(t,'xy(-5.5)','xy(-3.8)'),'extrude(body_plan, 18.5)','extrude(body_plan, 15.7)')
t=r(r(t,'screw_seat_plan on xy(13)','screw_seat_plan on xy(11.9)'),'depth: 6.1','depth: 5')
t=r(r(t,'fork_plan, depth: 11.4','fork_plan, depth: 9.7'),'  // 나사 모터의','  // why: 위와 아래 끝을 짧게 해서 고무 멈춤 자리를 만들었습니다\n  // 나사 모터의')
w(R+'wr_piston',t)
t=g(B+'wr_guide')
t=r(t,'depth: 38.2)','depth: 39)')
w(R+'wr_guide',t)
t=g(B+'motor_w')
t=add(t,'''  // 하우징 바닥의 강철 멈춤판. 위쪽 고무 멈춤이 여기에 붙습니다
  sketch stop_plan on xy(0) { outline = circle(r: 8.1, center: [0, 0]) - circle(r: 3.2, center: [0, 0]) }
  stop = extrude(stop_plan, 1.4)
''')
w(R+'motor_w',t.replace('mass 109.2 g','mass 110.5 g'))
pad='polygon([%s])'
from shapely.geometry import Polygon,Point
rw=Polygon([(7.3,-8.6),(12.6,-9.2),(14.8,-6.7),(14.8,6.7),(10.7,6.7),(10.7,1.7),(7.4,1.3)]).buffer(.25,join_style=2)
P=lambda s:'polygon([%s])'%', '.join('[%.2f, %.2f]'%(s*x,y) for x,y in rw.exterior.coords[:-1])
w(R+'wr_stops','''partdown 2
part "손목 나사 모터의 고무 멈춤" {
  material "polyurethane 95A" (density: 0.0012 g/mm3)
  color "#D9822B"
  made by mold then glue
  // why: 피스톤이 허용 범위를 약 0.2 mm 넘으면 닿습니다. 위 고무(90A)는 모터의 강철판에, 아래 고무(95A)는 안내 통 바닥에 붙입니다
  // why: 모터 속도 160 mm/s로 닿으면 아래 약 1,100 N, 위 약 1,460 N입니다. 끝 3 mm에서는 구동 기판이 속도를 120 mm/s로 줄입니다
  sketch top_plan on xy(868.55) { outline = circle(r: 5.9, center: [12.7, 0]) - circle(r: 3.6, center: [12.7, 0]) + (circle(r: 5.9, center: [-12.7, 0]) - circle(r: 3.6, center: [-12.7, 0])) }
  top = extrude(top_plan, 2.4)
  sketch low_plan on xy(827.05) { outline = (circle(r: 6.1, center: [12.7, 0]) - %s) + (circle(r: 6.1, center: [-12.7, 0]) - %s) }
  low = extrude(low_plan, 2.6)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
}
'''%(P(1),P(-1)))
a=open(R+'main.asm.txt').read()
if 'wr_stops' not in a:
    a=r(a,'  use wr_piston = part(','  use wr_stops = part("wr_stops.part", copies: 2)\n  use wr_piston = part(')
    for i,s in enumerate(('left','right')):
        L='  joint %s_wr_guide = fixed(wrist_sleeve_%s.o, wr_guide[%d].o, same_way: true)\n'%(s,s[0],i)
        a=r(a,L,L+'  joint %s_wr_stops = fixed(wrist_sleeve_%s.o, wr_stops[%d].o, same_way: true)\n'%(s,s[0],i))
    open(R+'main.asm.txt','w').write(a)
