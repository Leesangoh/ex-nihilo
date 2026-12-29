"""The power box as two boards. Same circuit as power.py, cut between the blocks; the nets that cross go through one 20 pin header, VBUS and GND through studs."""
from power import power; from kb import Design,erc; from drive import EX
import re
A=('1','2','3','7'); 
def split():
    d=power(); out=[]
    side=lambda p:'A' if p['group'][0] in A and not (p['sym'] in('CONN6','CONN8') or p['val']=='120') else 'B'
    nets={s:{v for p in d.parts if side(p)==s for v in p['nets'].values() if v} for s in 'AB'}; x=sorted((nets['A']&nets['B'])-{'VBUS','GND'}); print('crossing',x)
    pins=(x+['GND']*20)[:20]; assert len(x)<=19
    for s,nm,ti in(('A','power_switch','Power box, lower board: cells, main switch, brake, fuses'),('B','power_supply','Power box, upper board: stop chain, supplies, watch controller')):
        e=Design(nm,ti,d.note); e.parts=[p for p in d.parts if side(p)==s]; g='9 Link to the other board'
        fp='Connector_PinHeader_2.00mm:PinHeader_2x10_P2.00mm_Vertical_SMD' if s=='A' else 'Connector_PinSocket_2.00mm:PinSocket_2x10_P2.00mm_Vertical_SMD'
        e.add('J90',EX,'CONN20','LINK',fp,{i+1:v for i,v in enumerate(pins)},g,height=8); e.add('J91',EX,'PAD1','VBUS STUD M3','exn:STUD',{1:'VBUS'},g,height=6); e.add('J92',EX,'PAD1','GND STUD M3','exn:STUD',{1:'GND'},g,height=6)
        e.flags=[n for n in {'A':['VBUS','GND','B0','BATF','BGND','REGIN','BMS_BAT','+5V','+12V','+3V3'],'B':['VBUS','GND','KEYED','+12V','+5V','VI_24','VI_18','BATF']}[s] if n in e.nets()]; out.append(e)
    return out
if __name__=='__main__':
    import collections,shutil
    t=open('ex.kicad_sym').read()
    if '"CONN20"' not in t:
        from hashlib import md5
        i=t.index('(symbol "CONN16"'); from kb import block
        b=block(t,i); n=20; h=(n+1)*2.54/2; top=round((n-1)*2.54/2/1.27)*1.27
        b=b.replace('CONN16','CONN20').replace('16 pin','20 pin'); b=re.sub(r'\(rectangle \(start [^)]*\) \(end [^)]*\)',f'(rectangle (start -3.81 {h:.2f}) (end 3.81 {-h:.2f})',b); k=b.index('(symbol "CONN20_1_1"')
        b=b[:k]+'(symbol "CONN20_1_1" '+''.join(f'(pin passive line (at -6.35 {top-q*2.54:.2f} 0) (length 2.54) (name "{q+1}" (effects (font (size 1.27 1.27)))) (number "{q+1}" (effects (font (size 1.27 1.27)))))' for q in range(n))+'))'
        t=t.rstrip()[:-1]+b+'\n)\n'; open('ex.kicad_sym','w').write(t)
    for e in split():
        shutil.copy('drive_S.kicad_pro',e.name+'.kicad_pro'); e.write_sch(e.name+'.kicad_sch'); v=erc(e.name+'.kicad_sch','e.json'); print(e.name,len(e.parts),len(e.nets()),dict(collections.Counter((x['severity'],x['type']) for x in v)),'single',[n for n,p in e.nets().items() if len(p)<2])
        for x in v:
            if x['severity']=='error': print(' ',x['type'],x['description'],[i['description'][:60] for i in x['items']])
