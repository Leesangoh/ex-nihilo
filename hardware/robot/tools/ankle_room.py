"""Room for the short ankle link at the ends of its travel, found with exact poses (mech.py)."""
import sys,re
D=sys.argv[1]+'/'
def ed(f,*P):
    t=open(D+f).read()
    for a,b in P: assert t.count(a)==1,(f,a[:60],t.count(a)); t=t.replace(a,b)
    open(D+f,'w').write(t)
ed('ank_crank_p.part.txt',
 ('  sketch arm_low_plan',"""  // space for the eye of the link when the toes go down. 3 mm of the plate remain
  sketch link_sweep_plan on xy(364) { outline = polygon([[96.5, -18], [104, -18], [104, 0.5], [96.5, -0.5]]) }
  link_sweep = cut(link_sweep_plan, depth: 3.0)
  link_sweep_foot = fillet(edges(near: [98, -0.3, 361]), 1.2)
  sketch arm_low_plan"""),
 ('  arm_top = extrude(arm_top_plan, 3.8)\n',"""  arm_top = extrude(arm_top_plan, 3.8)
  // corner that the neck of the link met with the toes fully up
  sketch arm_corner_plan on xy(382) { outline = polygon([[116.2, 10], [123, 10], [123, 15.5]]) }
  arm_corner = cut(arm_corner_plan, depth: 4.6)
  // corner that the neck of the link met with the toes fully down
  sketch arm_inner_plan on xy(382) { outline = circle(r: 6.2, center: [107, 5]) }
  arm_inner = cut(arm_inner_plan, depth: 4.6)
"""),
 ('origin: [99.654, -3.478, 363]','origin: [99.654, -3.478, 361.0]'))
ed('ank_link_p.part.txt',
 ('  sketch eye_b_plan',"""  // the rim of the eye is bevelled so that a tilted link stays clear of crank and bell crank
  sketch rim_a_plan on place(origin: [114, 15, 373.2], z: [0, -1, 0], x: [1, 0, 0]) { half = polygon([[8.0, 2.6], [10.4, 1.68], [10.4, 3], [8.0, 3]]) }
  rim_a = cut(rim_a_plan, axis: y, at: 0)
  sketch rim_a2_plan on place(origin: [114, 15, 373.2], z: [0, -1, 0], x: [1, 0, 0]) { half = polygon([[8.0, -2.6], [10.4, -1.68], [10.4, -3], [8.0, -3]]) }
  rim_a2 = cut(rim_a2_plan, axis: y, at: 0)
  sketch eye_b_plan"""),
 ('  // towards the head of the crank screw',"""  sketch rim_b_plan on place(origin: [111.4, -10, 370.6], z: [0, 0, 1], x: [0, 1, 0]) { half = polygon([[6.4, -2.6], [10.4, -1.72], [10.4, -3], [6.4, -3]]) }
  rim_b = cut(rim_b_plan, axis: y, at: 0)
  sketch rim_b2_plan on place(origin: [111.4, -10, 370.6], z: [0, 0, 1], x: [0, 1, 0]) { half = polygon([[6.4, 2.6], [10.4, 1.72], [10.4, 3], [6.4, 3]]) }
  rim_b2 = cut(rim_b2_plan, axis: y, at: 0)
  // towards the head of the crank screw"""))
# the edge of the bell crank gets a shallow round scoop, so that no sharp corner is left. It is cut before the tube is added
t=open(D+'ank_bell_p.part.txt').read(); L=t.split('\n'); a=[k for k,l in enumerate(L) if l.startswith('  sketch down_0_plan') or l.startswith('  down_0 = ')]; assert len(a)==2
two=[L[k] for k in a]; L=[l for k,l in enumerate(L) if k not in a]; at=[k for k,l in enumerate(L) if l.startswith('  sketch tube_plan')][0]
L[at:at]=two+['  // rounds out the edge that the neck of the link met with the toes fully up','  sketch down_scoop_plan on place(origin: [120.54, 11.6, 380], z: [-0.26659, 0.96381, 0], x: [0, 0, 1]) { outline = circle(r: 18) }','  down_scoop = cut(down_scoop_plan, depth: 40)']
open(D+'ank_bell_p.part.txt','w').write('\n'.join(L))
# hip: a corner of the cup met the slot of the hip link when the leg moves inwards
ed('hip_cup.part.txt',('  frame stop_fit = ',"""  // corner that met the hip yoke with the legs together
  sketch link_room_plan on xz(-8.5) { outline = polygon([[62.2, 789.5], [73, 789.5], [73, 796], [64.6, 796], [64.6, 799.4], [62.2, 799.4]]) }
  link_room = cut(link_room_plan, depth: 4.5)
  frame stop_fit = """))
# the one bolt that the link passes over sits 2 mm deeper and is 2 mm shorter, left and right
for f,x,z,w in(('set_ank_p.part.txt','-7.654','[0.923880, 0.382683, 0]','[-0.382683, 0.923880, 0]'),('set_ank_pr.part.txt','7.654','[0.923880, -0.382683, 0]','[0.382683, 0.923880, 0]')):
    a=f'origin: [{x}, 18.478, 5], z: {z}, x: {w}) {{ half = polygon([[0, 0], [4, 0], [4, -0.15], [2, -2.3], [2, -14], [0, -14]])'
    ed(f,(a,a.replace('18.478, 5]','18.478, 3.0]').replace('-14]','-12]')),('M4x14 12.9, 6 pcs','M4x14 12.9, 5 pcs + M4x12 12.9, 1 pc'))
