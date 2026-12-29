from place_rect import *; from drive import drive,EX
def dW():
    d=drive('XS'); d.name='drive_W'; d.title='Wrist drive W'; d.parts=[p for p in d.parts if p['ref'] not in('U7','C22','C23')]
    d.add('J6',EX,'PADS6','MOTOR SENSOR','exn:PADS6',{1:'+3V3',2:'GND',3:'SCK',4:'MISO',5:'MOSI',6:'CS_MOTOR'},'5 Angle sensors: motor side on the board, output side on a cable',height=0); return d
def place():
    W,H=46,20; L=RLay(dW(),box(-W/2,-H/2,W/2,H/2).buffer(-1.5).buffer(1.5,12),[(-W/2+2.6,H/2-2.6),(W/2-2.6,-H/2+2.6)],so=2.1,sd=1.8,b_h=1.0,edge=.3,gap=.2)
    for i,p in enumerate('ABC'): L.putc(f'U{p}1',-3.5+9.5*i-3,-1.5,0); L.putc(f'RS{p}',-3.5+9.5*i-.5,4.6,0); L.putc(f'J{p}',-3.5+9.5*i-.5,8,0)
    L.putc('J1',-21.2,-6.2,90); L.putc('J2',-21.2,-2.4,90); L.putc('J5',-21,2.2,90); L.putc('J3',18.5,8.6); L.putc('J6',20.5,2.5,90); L.putc('J4',14,8.4,0,1)
    L.putc('U1',7.72,-1.5,0,1); L.put('U2',0,0,rot=0,xy=(-15,-6.3)); L.auto(['L1','U3'],sides=(0,)); L.auto(['U6'],sides=(0,)); L.auto(['UIA','UIB','UIC','U4','U5','TH1','Y1'],sides=(0,1))
    o,near,rest,bulk=fill(L); near2=L.owners(); near2.update({k:v for k,v in near.items()}); L.auto([x for x in o if L.p[x]['val']=='100n 100V'],near=near); L.auto(bulk,sides=(0,),near={b:[('1',np.array(L.padxy('ABC'[i%3] and f"U{'ABC'[i%3]}1",'10')[0]),1.)] for i,b in enumerate(bulk)})
    L.gap=.24; L.auto([x for x in o if x not in L.pos],near=near); L.auto([r for r in rest if r not in L.pos],near=near2); L.picture('W_place.png'); return L
if __name__=='__main__':
    import shutil,collections; from kb import erc; from pro import pro
    d=dW(); d.write_sch('drive_W.kicad_sch'); shutil.copy('drive_S.kicad_pro','drive_W.kicad_pro'); print(collections.Counter((x['severity'],x['type']) for x in erc('drive_W.kicad_sch','e.json')))
    L=place(); print(len(L.pos),'of',len(L.fps)); b=build(L,'drive_W.kicad_pcb',layers=8,thick=1.2); 
    A=[]
    for p in 'ABC':
        x,y,_,_=L.pos[f'U{p}1']; s=L.pos[f'RS{p}']; A.append(('SW_'+p,(0,),box(x-1,y-.6,x+3,s[1]+1)&box(x-1,y-.6,s[0]-.35,s[1]+1.2),5))
    planes(L,b,{'GND':[1,0,2,4,7]},{'VBUS':[3]},step=.45); power_layers(b,(1,3)); fillz(b); b.Save('drive_W.kicad_pcb'); pro('drive_W'); os.system('python3 drc.py drive_W.kicad_pcb 3 | cut -c1-250')
