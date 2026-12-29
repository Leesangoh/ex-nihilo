from place_rect import *; from hand import hand
def place():
    W,H=72,60; o=box(-W/2,-H/2,W/2,H/2).buffer(-3).buffer(3,16); holes=[(-W/2+3.6,-H/2+3.6),(W/2-3.6,-H/2+3.6),(-W/2+3.6,H/2-3.6),(W/2-3.6,H/2-3.6)]
    L=RLay(hand(),o,holes,so=2.4,sd=2.2,b_h=1.0)
    fx=3.95; pos={0:[(-W/2+fx,16.2-10.8*i,-90) for i in range(4)],1:[(-17.2+11.5*i,H/2-fx,180) for i in range(4)],2:[(W/2-fx,16.2-10.8*i,90) for i in range(4)],3:[(-24.6+10.3*i,-H/2+fx,0) for i in range(4)]}
    mcu={0:(-17,2),1:(0,14.5),2:(15.5,0),3:(-9,-13)}
    for q in range(4):
        L.put(f'U1{q}',0,0,rot={0:0,1:90,2:180,3:90}[q],xy=mcu[q])
        for m,(x,y,r) in enumerate(pos[q]): L.put(f'J4{q}{m}',0,0,rot=r,xy=(x,y)); L.put(f'J3{q}{m}',0,0,rot=r,xy=(x*(1 if q in(1,3) else .97),y*(1 if q in(0,2) else .97)),side=1)
    L.put('J1',0,0,rot=0,xy=(19.6,-H/2+3.2),side=1); L.put('J2',0,0,rot=0,xy=(19.6,-H/2+3.9))
    L.gap=.55
    for q in range(4): L.auto([f'U2{q}{m}' for m in range(4)],sides=(1,),near={f'U2{q}{m}':[(p,np.array(L.padxy(f'J3{q}{m}',n)[0]),1.) for p,n in(('10','1'),('12','3'))] for m in range(4)},W={'+18V':0,'DRV_ON':0,'+3V3':0})
    L.gap=.2; L.put('U1',0,0,rot=0,xy=(13,-12)); L.auto(['L1','U2','U3'],sides=(0,))
    for q in range(4): L.auto([f'Y1{q}'],sides=(0,1),near={})
    L.gap=.26; near=L.owners(); rest=[p['ref'] for p in L.d.parts if p['ref'] not in L.pos]; big=[r for r in rest if '1206' in L.p[r]['fp'] or '0805' in L.p[r]['fp']]
    L.auto(big,sides=(0,),near=near); L.auto([r for r in rest if r not in big],sides=(1,0),near=near); L.picture('hand_place.png'); return L
if __name__=='__main__':
    from pro import pro
    L=place(); print(len(L.pos),'of',len(L.fps)); b=build(L,'hand_drive.kicad_pcb',layers=6,thick=1.0); planes(L,b,{'GND':[1,0,5]},{'+18V':[4],'+3V3':[3]}); power_layers(b,(1,4)); fillz(b); b.Save('hand_drive.kicad_pcb'); pro('hand_drive'); os.system('python3 drc.py hand_drive.kicad_pcb 3 | cut -c1-260')
