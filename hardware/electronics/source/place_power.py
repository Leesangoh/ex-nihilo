from place_rect import *; from power2 import split
W,H=82,65; O=box(-W/2,-H/2,W/2,H/2).buffer(-3).buffer(3,16)
def by(L,**k): return [p['ref'] for p in L.d.parts if all(k2 in str(p[k1]) for k1,k2 in k.items())]
def A():
    L=RLay(split()[0],O,[(-38,-13.6),(38,-29.4),(-38.2,29.7),(38.2,29.7)] and [],so=3.2,sd=2.7,b_h=3); P={p['val']:p['ref'] for p in L.d.parts}
    con=['KNEE_L','LEG_L','WAIST','ARM_L','NECK','ARM_R','LEG_R','KNEE_R']; fu=[f'FB{i+1}' for i in range(8)]; net={p['ref']:p['nets'].get('2') for p in L.d.parts}
    for i,c in enumerate(con):
        x=-35.6+10.17*i; L.putc(P[c],x,23.2,90); f=next(q for q in fu if net[q]=='B_'+c); L.putc(f,x,8.6,90)
    for i in range(3): L.putc(f'CB{i+1}',-32.5+16.7*i,-6.6)
    L.putc('J21',-33.1,-25.0); L.putc('J20',-19.5,-25.3); L.putc('F1',-3.6,-27.6); L.putc(P['CELL TAPS'],-37.2,6.5,90,1); L.putc('U1',-23,6.5,0,1); L.putc('J90',20,-23,90); L.putc(P['BRAKE RESISTOR 3R 100W'],34.5,-6,90); L.putc('J91',13.7,-3); L.putc('J92',22.6,-3)
    q=by(L,sym='IPT015'); ch=[r for r in q if L.p[r]['nets']['2']=='BATF']; ds=[r for r in q if L.p[r]['nets']['2']=='VBUS']; br=[r for r in q if L.p[r]['nets']['2']=='GND'][0]
    for i in range(3): L.putc(ch[i],13.4+10.65*i,-22.5,270,1); L.putc(ds[i],13.4+10.65*i,-8.4,90,1)
    L.putc('RS1',-12.2,-20,0,1); L.putc(br,-2,-19,90,1)
    ic=[p['ref'] for p in L.d.parts if p['ref'] not in L.pos and len(L.pads[p['ref']])>2]; L.auto(ic,sides=(1,0)); 
    near=L.owners(); rest=[p['ref'] for p in L.d.parts if p['ref'] not in L.pos]; rest.sort(key=lambda r:-L.ex[r].area); L.gap=.42; L.auto(rest,sides=(1,0),near=near); L.picture('pa_place.png'); return L
def B():
    L=RLay(split()[1],O,[],b_h=2.7,gap=.25); P={p['val']:p['ref'] for p in L.d.parts}
    L.putc('J90',20,-23,90); L.putc('J91',13.7,-3); L.putc('J92',22.6,-3)
    L.putc('L24',-30,18); L.putc('L18',-10,18); L.putc(P['24 V OUT'],-32.8,-24.6,0); L.putc(P['18 V OUT'],-19,-24.6,0); L.putc(P['24 V COMPUTER'],-6,-27.6); L.putc(P['KEY SWITCH'],5.4,-27.6)
    g=['LEFT LEG WAIST BUS','RIGHT LEG NECK BUS','LEFT ARM BUS','RIGHT ARM BUS']
    for i,n in enumerate(g): L.putc(P[n],9.6+11.6*i if i<3 else 32.4,28.9 if i<3 else 21,0)
    for i,n in enumerate(('COMPUTER CAN','START, LAMPS, NTC')): L.putc(P[n],15+15.5*i if i==0 else 32,21 if i==0 else 13)
    for i,n in enumerate(('STOP BUTTON 2x NC','FAN 1','FAN 2','SWD')): L.putc(P[n],36,6-6.2*i)
    ic=[p['ref'] for p in L.d.parts if p['ref'] not in L.pos and len(L.pads[p['ref']])>2]; big=[r for r in ic if L.ex[r].area>18]; L.auto(big,sides=(1,)); L.auto([r for r in ic if r not in L.pos],sides=(1,0)); near=L.owners(); rest=[p['ref'] for p in L.d.parts if p['ref'] not in L.pos]; rest.sort(key=lambda r:-L.ex[r].area); L.auto(rest,sides=(1,0),near=near); L.picture('pb_place.png'); return L
def hullp(L,items,grow=.6):
    P=[]
    for r,n in items:
        x,y,rot,side=L.pos[r]
        for f in L.fps[r].Pads():
            if f.GetNumber()==n:
                b=f.GetBoundingBox(); c=f.GetPosition(); hw=max(b.GetWidth(),b.GetHeight())/2e6*.75
        for px,py in L.padxy(r,n): P.append(Point(px,py).buffer(hw))
    return unary_union(P).convex_hull.buffer(grow)
def areas_A(L):
    q=[p for p in L.d.parts if p['sym']=='IPT015N10N5']; ch=[p['ref'] for p in q if p['nets']['2']=='BATF']; ds=[p['ref'] for p in q if p['nets']['2']=='VBUS']; br=[p['ref'] for p in q if p['nets']['2']=='GND'][0]; fu=[f'FB{i+1}' for i in range(8)]; net={p['ref']:p['nets'] for p in L.d.parts}
    A=[('BATP',(0,2,3,5),hullp(L,[('J20','1'),('F1','1')]),6),('BATF',(3,5),hullp(L,[('F1','2')]+[(r,'2') for r in ch]),5),('MID',(3,5),hullp(L,[(r,'3') for r in ch+ds]),5),('B0',(0,2,5),hullp(L,[('J21','1'),('RS1','1')]),4),('VBUS',(0,3),hullp(L,[(f,'1') for f in fu]),4),('VBUS',(3,5),hullp(L,[(r,'2') for r in ds]+[(f,'1') for f in fu[2:4]+fu[6:]]),3)]
    for f in fu:
        c=[p['ref'] for p in L.d.parts if p['nets'].get('1')==net[f]['2'] and p['ref'][0]=='J'][0]; A.append((net[f]['2'],(0,5),hullp(L,[(f,'2'),(c,'1')]),6))
    d=[p['ref'] for p in L.d.parts if p['val']=='STPS10H100'][0]; j=[p['ref'] for p in L.d.parts if p['nets'].get('2')=='BR_R' and p['ref'][0]=='J'][0]; A.append(('BR_R',(5,),hullp(L,[(br,'3'),(d,'2')]),6)); return A
def areas_B(L):
    A=[]; n=lambda f:[p['ref'] for p in L.d.parts if f(p)]
    for a,v in(('_24','+24V'),('_18','+18V')):
        hs=n(lambda p:p['sym']=='BSC035N10NS5' and p['nets']['5']=='VI'+a)[0]; ls=n(lambda p:p['sym']=='BSC035N10NS5' and p['nets']['5']=='SW'+a)[0]; l='L'+a[1:]; ci=n(lambda p:p['val']=='4.7u 100V' and p['nets']['1']=='VI'+a); co=n(lambda p:p['nets'].get('1')==v and '35V' in p['val']); jo=n(lambda p:p['nets'].get('1')==v and p['ref'][0]=='J')
        A+=[('SW'+a,(0,5),hullp(L,[(hs,'2'),(ls,'5'),(l,'1')],.4),7),('VI'+a,(2,5),hullp(L,[(hs,'5'),('F'+a[1:],'2')]+[(c,'1') for c in ci]),5),(v,(2,3),hullp(L,[(l,'2')]+[(c,'1') for c in co]+[(q,'1') for q in jo]),4 if a=='_24' else 5)]
    return A
if __name__=='__main__':
    from pro import pro
    for f,n,ar in((A,'power_switch',areas_A),(B,'power_supply',areas_B)):
        if len(sys.argv)>1 and n not in sys.argv: continue
        L=f(); print(n,len(L.pos),'of',len(L.fps)); AR=ar(L); b=build(L,n+'.kicad_pcb',layers=6,thick=1.6); planes(L,b,{'GND':[1,0,2,3,5]},{'VBUS':[4]},areas=AR); power_layers(b,(1,4)); fillz(b); b.Save(n+'.kicad_pcb'); pro(n); os.system(f'python3 drc.py {n}.kicad_pcb 3 | cut -c1-280')
