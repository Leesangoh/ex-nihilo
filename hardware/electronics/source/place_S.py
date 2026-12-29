from pcb import *
def place(quiet=False):
    L=Lay('S',edge=.22,gap=.12); r=26.12
    for p,a in(('A',(41.4,55.1)),('B',(161.4,175.1)),('C',(289.7,303.3))):
        for i,t in enumerate(a): L.put(f'U{p}{i+1}',r,t,rot=t-90+(0 if (p,i)==('C',1) else 180))
    for j,x in(('J1',3.25),('J2',-3.25)): L.put(j,0,0,rot=0,xy=(x,-26.4))
    L.put('J5',0,0,rot=0,xy=(0,-26.6)); L.put('J3',25.2,90,rot=0)
    for p,a in(('A',67.6),('B',187.6),('C',299.2)):
        L.put(f'J{p}',25.5,a,rot=a,side=1); L.put(f'RS{p}',26.2,a-4.6,rot=a-4.6,side=1)
    L.put('U7',26.2,99,rot=99,side=1)
    L.put('L1',26.4,121.4,rot=31.4); L.put('U2',26.3,112,rot=22); L.put('U3',26.2,104.3,rot=14)
    L.put('U1',26.45,226,rot=225,side=1); L.put('U6',26.4,241,rot=241)
    L.auto(['UIA','UIB','UIC'],sides=(0,),near={f'UI{p}':(L.padxy(f'RS{p}','2')[0],3.) for p in 'ABC'})
    L.auto(['TH1'],sides=(0,),near={'TH1':(L.padxy('UA1','5')[0],1.)})
    o,near,rest,bulk=fill(L)
    caps=[c for c in bulk]; n=len(caps)
    for c,(ref) in zip(caps,['UA1','UA2','UB1','UB2','UC1','UC2']*4): near[c]=(L.padxy(ref,'10')[0],1.)
    L.auto([x for x in o if L.p[x]['val']=='100n 100V'],near=near)
    L.auto(caps,sides=(0,),near=near)
    L.gap=.2; L.auto([x for x in o if x not in L.pos],near=near)
    L.auto(['Y1','U4','U5'],sides=(1,0)); 
    L.auto(rest,near=common_near(L,near))
    L.picture('S_place.png'); return L
if __name__=='__main__': L=place(); print(len(L.pos),'of',len(L.fps)); b=build(L,'drive_S.kicad_pcb'); check_pos(L,b); c=copper(L,b); print({q:v for q,v in c.items() if q[0][0]=='U' or q[0][:2] in('RS','JA','JB','JC','J1','J2')}, 'pads without via',[q for q,v in c.items() if v==0]); power_layers(b,(1,3)); fillz(b); b.Save('drive_S.kicad_pcb')
