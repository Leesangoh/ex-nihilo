import re
P='WORK/project/'; t=open(P+'shin.part.txt').read(); k=t.rstrip().rfind('}')
line=re.search(r'  let core_curves = [^\n]*\n',t)[0]
add='''  sketch back_a_plan on xz(-16) { outline = rect(140, 126.5, center: [92, 298.7]) }
  back_a = extrude(back_a_plan, -60)
'''
# the back shell: outer skin minus inner skin, y above 16, z 235.5 to 405
s=t.index('  // hollow'); e=t.index('  // end of hollow\n')
inc=re.findall(r'  let in_[^\n]*\n',t[s:e])
# start again from the skin: build the shell alone and join it through an import free trick: cut the front off a second body is not possible, so keep the back wall in place of the opening
u=t
u=re.sub(r'\+ rect\(8[14]\.[68], 80, center: \[92, 55\.0\]\)','',u); u=re.sub(r'\+ rect\(66\.6, 80, center: \[92, 48\]\)','',u)
u=re.sub(r'  sketch calf_off_plan[^\n]*\n[^\n]*\n','',u); u=re.sub(r'  sketch calf_off_b_plan[^\n]*\n[^\n]*\n','',u); u=re.sub(r'  sketch cover_(bridge|tongue|tap)_plan[^\n]*\n[^\n]*\n','',u)
u=re.sub(r'  sketch bell_way_plan[^\n]*\n[^\n]*\n','',u); u=re.sub(r'  sketch crank_room_plan on xy\(374\) \{ outline = circle\(r: 37\.5, center: \[92, 15\]\) \+ rect\(75, 80, center: \[92, 55\]\)','  sketch crank_room_plan on xy(374) { outline = circle(r: 37.5, center: [92, 15])',u); u=u.replace('rect(44, 90, center: [107, 19])','rect(44, 64, center: [107, 6])')
open('WORK/solid/shin.part.txt','w').write(u)
# the shell of the lid stays whole in this test shape: the thread holes end at the seam
t=open('WORK/solid/shin.part.txt').read(); n=t.count('cut(calf_taps_plan, depth: 40)')+t.count('cut(calf_taps_b_plan, depth: 40)'); assert n==2
t=t.replace('cut(calf_taps_plan, depth: 40)','cut(calf_taps_plan, depth: 10)').replace('cut(calf_taps_b_plan, depth: 40)','cut(calf_taps_b_plan, depth: 10)'); open('WORK/solid/shin.part.txt','w').write(t)
