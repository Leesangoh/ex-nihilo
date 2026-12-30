import json,math,re,sys

P=sys.argv[1]; pre=sys.argv[2] if len(sys.argv)>2 else ''   # folder, file prefix
D=json.load(open('parts.json'))['hand_drive']; f=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if abs(v)>1e-4 else '0'
Z0=60; YB=18.9; YT=19.9
def rect(p,g=0):
    a=math.radians(p['r']); ox=p['ox']*(1 if p['side']=='T' else -1); oy=p['oy']
    x=p['x']+ox*math.cos(a)-oy*math.sin(a); y=p['y']+ox*math.sin(a)+oy*math.cos(a); r=((-p['r']+90)%180)-90
    return f"rect({f(p['w']+2*g)}, {f(p['h']+2*g)}, center: [{f(-x)}, {f(y+Z0)}]"+(f", turn: {f(r)} deg)" if abs(r)>.01 else ')')
def cls(p):
    k=p['k']
    if k.startswith('C_'): return 'cap','#b79a5a'
    if k.startswith('R_'): return 'res','#26282c'
    if k in('PADS','PWR2','TestPoint'): return 'pad','#c0642c'
    if k.startswith('L_'): return 'coil','#6d7076'
    if k.startswith(('Hirose','JST')): return 'plug','#e6e0cf'
    return 'chip','#1f2226'
G={}
for p in D:
    if not p['fp'] or p['k'].startswith('JST'): continue
    n,c=cls(p); z=p['z'] or .1
    if p['k'].startswith('L_'): z=1.8
    G.setdefault((p['side'],n,c,z),[]).append(p)
s=[];col=[]
for (sd,n,c,z,i),L in sorted((K+(i,),L[i:i+30]) for K,L in G.items() for i in range(0,len(L),30)):
    nm=f"{n}_{'top' if sd=='T' else 'back'}_{int(round(z*100))}"+('' if i==0 else 'bcdef'[i//30-1])
    y=YT if sd=='T' else YB
    s.append(f"  sketch {nm}_plan on xz({f(-y)}) {{ {nm} = "+' + '.join(rect(p) for p in L)+' }')
    s.append(f"  {nm} = extrude({nm}_plan, {f(z)}{', down: true' if sd=='T' else ''})"); col+=[f'  color {nm}.{e} "{c}"' for e in('end','sides')]
H=[(x,z) for x in(-32.4,32.4) for z in(33.6,86.4)]
c4=lambda r:' + '.join(f'circle(r: {r}, center: [{x}, {z}])' for x,z in H)
open(f'{P}/{pre}hand_board.part.txt','w').write(f'''partdown 2
part "hand drive board" {{
  material "FR4 board" (density: 0.0019 g/mm3)
  color "#2e6b4f"
  bought
  designation "own FOC drive board of the hand 72 x 60 x 1.0, KiCad file hand_drive. Six layers, 18 V supply"
  // Board that runs 16 motors. The drive chips are on the side of the hand, the controllers and the angle sensor connectors on the outside
  sketch pcb_plan on xz({f(-YB)}) {{ outline = rect(72, 60, center: [0, {Z0}], corner: 3) - ({c4(1.1)}) }}
  pcb = extrude(pcb_plan, {f(YT-YB)}, down: true)
'''+'\n'.join(s+col)+'''
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
''')
t=open(f'{P}/{pre}palm_shell.part.txt').read().replace('''  material "PA12"
  color''','''  material "PA66-GF30, V-0" (density: 0.00137 g/mm3)
  color''',1).replace('''  or made by print(process: "SLS"), material "PA12"
''','''  or made by print(process: "SLS"), material "PA12", warning "Ordinary PA12 keeps burning once lit. Use only flame retardant powder of class V-0"
''',1); a=t.index('  let skin_z ='); b=t.index('  skin_body = sew'); skin=t[a:b]
add=f'''  // four posts for the drive board. An M2 brass insert is melted into each
  sketch board_post_plan on xz({f(-YB)}) {{ outline = {c4(2.4)} }}
  board_posts = extrude(board_post_plan, 3.7)
  // six slits through which the motor wires come up to the board. Split up so that the back of the hand stays strong
  sketch wire_way_plan on xz(-9) {{ outline = rect(17, 2, center: [-10.5, 88.2], corner: 0.9) + rect(17, 2, center: [10.5, 88.2], corner: 0.9) + rect(16, 2, center: [-8, 31.8], corner: 0.9) + rect(16, 2, center: [10.5, 31.8], corner: 0.9) + rect(2, 18, center: [-34.6, 50.5], corner: 0.9) + rect(2, 18, center: [-34.6, 70.5], corner: 0.9) + rect(2, 18, center: [34.6, 50.5], corner: 0.9) + rect(2, 18, center: [34.6, 70.5], corner: 0.9) }}
  wire_ways = cut(wire_way_plan, depth: 11)
  sketch insert_plan on xz({f(-YB+3)}) {{ outline = {c4(1.6)} }}
  insert_seats = cut(insert_plan, depth: 3.1)
'''
if 'board_posts' not in t:
    i=t.index('  frame base'); t=t[:i]+add+t[i:]; open(f'{P}/{pre}palm_shell.part.txt','w').write(t)
TOP=23.7; IN=22.1
open(f'{P}/{pre}back_cover.part.txt','w').write(f'''partdown 2
part "hand back cover" {{
  material "PA66-GF30, V-0" (density: 0.00137 g/mm3)
  color "#2B2E33"
  made by injection_mold then coat
  or made by print(process: "SLS"), material "PA12", warning "Ordinary PA12 keeps burning once lit. Use only flame retardant powder of class V-0"
  // Plate over the drive board. Follows the curve of the hand and is flat outside
  sketch cover_plan on xz(-6) {{ outline = rect(79.6, 67.6, center: [0, {Z0}], corner: 9) }}
  cover = extrude(cover_plan, {f(TOP-6)}, down: true)
  soft = fillet(edges(cover.end, cover.sides), 3)
  // room for board and parts
  sketch room_plan on xz(-6) {{ outline = rect(76.4, 64.4, center: [0, {Z0}], corner: 7.4) }}
  room = cut(room_plan, depth: {f(IN-6)})
  // posts through which the screws press the board
  sketch post_plan on xz({f(-YT)}) {{ outline = {c4(2.3)} }}
  posts = extrude(post_plan, {f(IN-YT+.4)}, down: true)
  // hollowed to the curve of the hand back
{skin}  back_fit = cut(sew: [skin_curves])
  // clears the bulge of the palm base at the thumb
  sketch heel_gap_plan on xz(-6) {{ outline = rect(12, 16, center: [-38, 28]) }}
  heel_gap = cut(heel_gap_plan, depth: 7)
  // mark
  sketch mark_plan on cover.end {{ mark = circle(r: 7, center: [0, {Z0}]) - circle(r: 5.7, center: [0, {Z0}]) }}
  mark = cut(mark_plan, depth: 0.4)
  color mark.floor "#b8693a"
  screw_ways = hole(cover.end, at: [{', '.join(f'[{x}, {z}]' for x,z in H)}], d: 2.2, counterbore_d: 4.2, counterbore_depth: 1.2)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
open(f'{P}/{pre}cover_screws.part.txt','w').write(f'''partdown 2
part "hand back cover screws" {{
  material "Alloy steel"
  color "#53585f"
  bought
  designation "ISO 14580 M2 x 6, low head, 4 pcs"
  sketch shank_plan on xz({f(-(TOP-7))}) {{ outline = {c4(.98)} }}
  shanks = extrude(shank_plan, 6.9, down: true)
  sketch head_plan on xz({f(-(TOP-1.1))}) {{ outline = {c4(1.9)} }}
  heads = extrude(head_plan, 0.95, down: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
''')
m=f'{P}/{pre}main.asm.txt' if not pre else None
if m:
    t=open(m).read()
    if 'hand_board' not in t:
        t=t.replace('  use palm_pad = part("palm_pad.part")\n','  use palm_pad = part("palm_pad.part")\n  use hand_board = part("hand_board.part")\n  use back_cover = part("back_cover.part")\n  use cover_screws = part("cover_screws.part")\n')
        t=t.replace('  joint palm_pad_seat = ','  // drive board and cover on the back of the hand\n  joint hand_board_seat = fixed(chassis.base, hand_board.base, same_way: true)\n  joint back_cover_seat = fixed(chassis.base, back_cover.base, same_way: true)\n  joint cover_screw_seat = fixed(chassis.base, cover_screws.base, same_way: true)\n  joint palm_pad_seat = ')
        open(m,'w').write(t)
