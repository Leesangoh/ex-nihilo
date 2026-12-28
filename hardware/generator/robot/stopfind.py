from fk7 import *
import sys
def sub(j):
    s={j}
    ch=True
    while ch:
        ch=False
        for n,(p,_,_) in F.J.items():
            if p in s and n not in s: s.add(n); ch=True
    return s
LK={b[0]:b[1] for b in F.bodies}
only=sys.argv[1:]
JS=['waist_yaw','waist_roll','waist_pitch','neck_yaw']+['left_'+x for x in 'hip_pitch hip_roll hip_yaw knee ankle_pitch ankle_roll shoulder_pitch shoulder_roll shoulder_yaw elbow wrist_yaw'.split()]
HAND=re.compile('index|middle|ring_(root|base|bone|tip)|little|thumb|palm|web|chassis|camera')
for j in only or JS:
    s=sub(j); par_=F.J[j][0]
    ch=[n for n in B if LK[n] in s and not HAND.match(n)]; near={par_ or 'pelvis'}; 
    p=par_
    if p: near.add(F.J[p][0] or 'pelvis')
    pa=[n for n in B if LK[n] in near and not HAND.match(n)]
    ch=[n for n in ch if LK[n]==j or F.J[LK[n]][0]==j]
    if j=='left_shoulder_pitch' or j=='left_shoulder_roll': q0={}
    ra='|'.join(map(re.escape,ch)); rb='|'.join(map(re.escape,pa))
    for e in (0,1):
        lim=F.LIM[j][e]; sg=-1 if e==0 else 1
        q0={'left_shoulder_roll':3} if 'shoulder' in j else {}
        base=clash(ra,rb,{'a':{**q0,j:lim}},min_v=.5,quiet=True); seen=set(base); print(f'## {j} {lim:+.0f}  at limit already:',[k for k in base if not any(SOFT.search(n) for n in k)][:6])
        hits=0
        for d in (1,2,3,4,5,6,8,10,12,15,20):
            c=clash(ra,rb,{'a':{**q0,j:lim+sg*d}},min_v=.5,quiet=True)
            for k,v in c.items():
                if k in seen: continue
                seen.add(k)
                if any(SOFT.search(n) for n in k) : continue
                print(f'   +{d}',k,v['a']); hits+=1
            if hits>=3: break
