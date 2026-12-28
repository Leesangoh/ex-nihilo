import re,collections
soft=("pelvis_knit",'hip_knit','hip_seat','hip_fill','waist_knit','neck','sole','l_','web','elbow_knit','knee_knit')
hand=re.compile(r'(chassis|hand_ball|wrist_frame|palm_|web|camera|thumb|index|middle|ring|little)')
rows=[]
for l in open('WORK/tmp5931/overlaps.txt'):
    m=re.match(r'OVERLAP (\S+) and (\S+): about ([\d.]+) mm.*?(?:with (\S+) at (.*) deg)?$',l.strip())
    if not m: continue
    a,b,d,j,v=m.groups()
    if not j or j.startswith('right_') : continue
    if any(n.startswith(s) for n in(a,b) for s in soft): continue
    vs=[float(x) for x in v.split(',')]; rows.append((j,a,b,float(d),min(vs),max(vs)))
sd=lambda n:'L' if n.endswith('_l') else 'R' if n.endswith('_r') else 'C'
print('--- same side or centre'); 
for r in sorted(rows):
    x=(sd(r[1]),sd(r[2]))
    hb=bool(hand.match(r[1]))!=bool(hand.match(r[2]))
    if set(x)=={'L','R'} : continue
    print(r)
print('--- left with right'); c=collections.defaultdict(list)
for r in rows:
    if {sd(r[1]),sd(r[2])}=={'L','R'}: c[r[0]].append(r)
for j,v in c.items(): print(j,len(v),'from',min(v,key=lambda r:min(abs(r[4]),abs(r[5])))[1:])
