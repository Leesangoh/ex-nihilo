from pcb import *
C=dict( # chip centre radius, first chip angle per phase, pitch in degrees, shunt (r, dangle), pad (r,dangle), power pads x,y, encoder r,angle, buck angle, mcu (r,angle), can angle
 M=dict(rc=33.35,a0=(39.2,93.0,159.2),pit=8.25,sh=(30.9,31.3),pad=(31.2,40.2),pw=(3.95,-34.1),enc=(34.6,287),buck=(33.3,340),mcu=(33.6,232),can=(33.2,244),j3=(30.6,318),rad=True),
 F=dict(rc=47.6,a0=(37.5,90.0,157.5),pit=5.9,sh=(44.4,24.5),pad=(44.6,33.5),pw=(4.1,-51.0),enc=(52.0,290),buck=(48.2,340),mcu=(48.2,232),can=(48.2,242),j3=(43.0,318),rad=True),
 XS=dict(rc=17.05,a0=(47.0,109.0,168.5),pit=0,sh=(17.0,12.5),pad=(15.4,21.0),pw=(2.45,-17.6),enc=(17.0,292),buck=(16.9,344.5),mcu=(17.0,236),can=(16.0,313),j3=(14.9,88),rad=False))
def place(k):
    c=C[k]; L=Lay(k,edge=.25,gap=.15); n=L.d.parts; N=sum(1 for q in n if q['ref'][:2]=='UA')
    for p,a in zip('ABC',c['a0']):
        for i in range(N): t=a+i*c['pit']; L.put(f'U{p}{i+1}',c['rc'],t,rot=t+180 if c['rad'] else t+90)
        e=a+(N-1)*c['pit'] if not c['rad'] else a
        L.put(f'RS{p}',c['sh'][0],e+c['sh'][1],rot=e+c['sh'][1]+(90 if c['rad'] else 0),side=1); L.put(f'J{p}',c['pad'][0],e+c['pad'][1],rot=e+c['pad'][1],side=1)
    x,y=c['pw']; L.put('J1',0,0,rot=0,xy=(x,y)); L.put('J2',0,0,rot=0,xy=(-x,y)); L.put('J5',0,0,rot=0,xy=(0,y+(0 if k!='F' else 0)))
    L.put('U7',c['enc'][0],c['enc'][1],rot=c['enc'][1],side=1); r,a=c['mcu']; L.put('U1',r,a,rot=45*round(a/45),side=1); L.put('U6',c['can'][0],c['can'][1],rot=c['can'][1])
    L.put('J3',c['j3'][0],c['j3'][1],rot=c['j3'][1]-90)
    r,a=c['buck']; d=np.degrees(1/r); L.put('U2',r,a,rot=a-90); L.auto(['L1'],sides=(0,),near={'L1':[('1',L.padxy('U2','1')[0],3.)]})
    L.auto(['U3'],sides=(0,),near={'U3':(L.padxy('L1','2')[0],1.)})
    L.auto(['UIA','UIB','UIC'],sides=(0,),near={f'UI{p}':(L.padxy(f'RS{p}','2')[0],3.) for p in 'ABC'}); L.auto(['TH1'],sides=(0,),near={'TH1':(L.padxy('UA1','5')[0],1.)})
    o,near,rest,bulk=fill(L); ch=[f'U{p}{i+1}' for i in range(N) for p in 'ABC']
    for q,b in enumerate(bulk): near[b]=[('1',np.array(L.padxy(ch[q%len(ch)],'10')[0]),1.)]
    L.auto([x for x in o if L.p[x]['val']=='100n 100V'],near=near); L.auto(bulk,sides=(0,),near=near); L.gap={'M':.27}.get(k,.2)
    L.auto([x for x in o if x not in L.pos],near=near); L.auto(['Y1','U4','U5'],sides=(1,0)); L.auto(rest,near=common_near(L,near)); L.picture(f'{k}_place.png'); return L
def place_L():
    L=Lay('L',edge=.4,gap=.15); n=L.d.parts; L.put('U7',0,0,rot=0,xy=(0,0)); L.free[0]=L.free[0]-Point(0,0).buffer(6.5)
    for p,a in zip('ABC',(50.4,80.55,110.7)):
        for i in range(4): L.put(f'U{p}{i+1}',42,a+6.3*i,rot=a+6.3*i+180,side=1)
    for p,x in zip('ABC',(3.7,0,-3.7)): L.put(f'J{p}',0,0,rot=90,xy=(x,49.4))
    L.put('RSA',48.6,76.2,rot=76.2+90); L.put('RSB',43.4,90,rot=90); L.put('RSC',48.6,103.8,rot=103.8-90)
    L.put('J1',0,0,rot=0,xy=(6.2,-48.7)); L.put('J2',0,0,rot=0,xy=(-6.2,-48.7)); L.put('J5',0,0,rot=90,xy=(49.4,0))
    L.put('U1',0,0,rot=45,xy=(20,3)); L.put('U6',0,0,rot=0,xy=(38,0)); L.put('U2',0,0,rot=0,xy=(-20,-16)); L.auto(['L1'],sides=(0,),near={'L1':[('1',L.padxy('U2','1')[0],3.)]}); L.put('J3',0,0,rot=0,xy=(15,-20)); L.put('J4',0,0,rot=0,xy=(-14,19))
    L.auto(['U3'],sides=(0,),near={'U3':(L.padxy('L1','2')[0],1.)}); L.auto(['UIA','UIB','UIC'],sides=(0,),near={f'UI{p}':(L.padxy(f'RS{p}','1')[0],3.) for p in 'ABC'}); L.auto(['TH1'],sides=(1,),near={'TH1':(np.array(pol(42,45)),1.)})
    o,near,rest,bulk=fill(L); ch=[f'U{p}{i+1}' for i in range(4) for p in 'ABC']
    for q,b in enumerate(bulk): near[b]=[('1',np.array(L.padxy(ch[q%12],'10')[0]),1.)]
    L.auto([x for x in o if L.p[x]['val']=='100n 100V'],near=near,sides=(0,)); L.auto(bulk,sides=(0,),near=near); L.gap=.35
    L.auto([x for x in o if x not in L.pos],near=near,sides=(0,1)); L.auto(['Y1','U4','U5'],sides=(0,)); L.auto(rest,near=common_near(L,near),sides=(0,)); L.picture('L_place.png'); return L
if __name__=='__main__':
    from pro import pro
    for k in sys.argv[1:]:
        L=place(k) if k!='L' else place_L(); print(k,len(L.pos),'of',len(L.fps)); b=build(L,f'drive_{k}.kicad_pcb'); cnt=copper(L,b,sw=(5,) if k=='XS' else (5,6)); print({q:v for q,v in cnt.items() if q[1] in('8','9','10') and q[0][0]=='U'}); power_layers(b,(1,3)); fillz(b); b.Save(f'drive_{k}.kicad_pcb'); pro(f'drive_{k}'); os.system(f'python3 drc.py drive_{k}.kicad_pcb 3')
