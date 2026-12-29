"""Small kit: one parts list with nets gives a KiCad 9 schematic (labels at every pin) and a KiCad 9 board with the same nets."""
import re,uuid,math,subprocess,json,os
SYM='/usr/share/kicad/symbols/'; FPD='/usr/share/kicad/footprints/'; _c={}
def U(*a): return str(uuid.uuid5(uuid.NAMESPACE_URL,'exnihilo/'+'/'.join(map(str,a))))
def block(t,i):
    d=0; q=False; j=i
    while j<len(t):
        ch=t[j]
        if ch=='"' and t[j-1]!='\\': q=not q
        elif not q:
            d+=(ch=='(')-(ch==')')
            if d==0: return t[i:j+1]
        j+=1
def libtxt(l):
    if l not in _c: _c[l]=open(l if l.endswith('.kicad_sym') else SYM+l+'.kicad_sym').read()
    return _c[l]
def symbol(lib,n):
    """flattened symbol text and its pins [(number,name,type,x,y,angle)]"""
    t=libtxt(lib); b=block(t,t.index(f'(symbol "{n}"')); e=re.search(r'\(extends "([^"]+)"\)',b)
    if e:
        p,_=symbol(lib,e[1]); p=p.replace(f'(symbol "{e[1]}"',f'(symbol "{n}"',1); p=re.sub(r'\(symbol "'+re.escape(e[1])+r'_(\d+_\d+)"',lambda m:f'(symbol "{n}_{m[1]}"',p)
        for pr in('Value','Footprint','Datasheet','Description'):
            v=re.search(r'\(property "'+pr+r'" ("(?:[^"\\]|\\.)*")',b)
            if v: p=re.sub(r'(\(property "'+pr+r'" )"(?:[^"\\]|\\.)*"',lambda m:m[1]+v[1],p,count=1)
        b=p
    pins=[]
    for m in re.finditer(r'\(pin (\w+) \w+',b):
        s=block(b,m.start()); x,y,a=re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',s).groups(); pins.append((re.search(r'\(number "([^"]*)"',s)[1],re.search(r'\(name "([^"]*)"',s)[1],m[1],float(x),float(y),float(a)))
    return b,pins
class Design:
    def __init__(s,name,title,note=''): s.name,s.title,s.note,s.parts,s.flags=name,title,note,[],[]
    def add(s,ref,lib,sym,val,fp,nets,sheetgroup='',mpn='',dnp=False,height=None):
        _,pins=symbol(lib,sym); nums={p[0] for p in pins}; nm={}
        for p in pins: nm.setdefault(p[1],[]).append(p[0])
        d={}
        for k,v in nets.items():
            k=str(k)
            if k in nums: d[k]=v
            elif k in nm:
                for n in nm[k]: d[n]=v
            else: raise KeyError(f'{ref} {sym}: pin {k}? {sorted(nm)}')
        miss=[p for p in pins if p[0] not in d and p[2]!='no_connect']
        if miss: raise KeyError(f'{ref} {sym}: open pins {[(p[0],p[1]) for p in miss]}')
        s.parts.append(dict(ref=ref,lib=lib,sym=sym,val=val,fp=fp,nets=d,group=sheetgroup,mpn=mpn,dnp=dnp,h=height)); return s
    def nets(s):
        o={}
        for p in s.parts:
            for k,v in p['nets'].items():
                if v is not None: o.setdefault(v,[]).append((p['ref'],k))
        return o
    def bom(s): return [(p['ref'],p['val'],p['mpn'],p['fp'],p['h'],p['dnp']) for p in s.parts]
    def write_sch(s,path):
        libs={}; body=[]; root=U(s.name); g={}
        for p in s.parts: g.setdefault(p['group'],[]).append(p)
        X0=25.4; y=30.48; W=560; pw=0
        q=lambda v:round(v/1.27)*1.27
        def lab(net,x,yy,a,k):
            just='left' if a in(0,90) else 'right'
            return f'(global_label "{net}" (shape passive) (at {x:.2f} {yy:.2f} {a}) (effects (font (size 1 1)) (justify {just})) (uuid "{U(s.name,k,"l")}"))'
        for gi,(gn,ps) in enumerate(g.items()):
            body.append(f'(text "{gn}" (exclude_from_sim no) (at {X0:.2f} {y:.2f} 0) (effects (font (size 3 3) bold) (justify left)) (uuid "{U(s.name,"t",gn)}"))'); y+=7.62; x=X0; rowh=0
            for p in ps:
                b,pins=symbol(p['lib'],p['sym']); lid=(os.path.basename(p['lib'])[:-10] if p['lib'].endswith('.kicad_sym') else p['lib'])+':'+p['sym']
                libs[lid]=re.sub(r'\(symbol "'+re.escape(p['sym'])+'"',f'(symbol "{lid}"',b,count=1)
                xs=[a[3] for a in pins]; ys=[a[4] for a in pins]; ln=max([len(v or '') for v in p['nets'].values()]+[3])*1.0+3; vert=any(a[5] in(90,270) for a in pins)
                w=max(xs)-min(xs)+2*ln; h=max(ys)-min(ys)+(2*ln if vert else 6)+6
                if x+w>W: x=X0; y+=rowh+5.08; rowh=0
                cx=q(x+ln-min(xs)); cy=q(y+(ln if vert else 3)+4+max(ys)); x+=w+7.62; rowh=max(rowh,h); r=p['ref']
                pr=''.join(f'(property "{k}" "{v}" (at {px:.2f} {py:.2f} 0) (effects (font (size 1.27 1.27)){hid}))' for k,v,px,py,hid in(('Reference',r,cx,q(cy-max(ys))-(ln if vert else 0)-3.8,''),('Value',p['val'],cx,q(cy-max(ys))-(ln if vert else 0)-1.9,''),('Footprint',p['fp'],cx,cy,'(hide yes)'),('Datasheet','',cx,cy,'(hide yes)'),('MPN',p['mpn'],cx,cy,'(hide yes)')))
                body.append(f'(symbol (lib_id "{lid}") (at {cx:.2f} {cy:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {"yes" if p["dnp"] else "no"}) (uuid "{U(s.name,r)}") {pr} '+''.join(f'(pin "{n[0]}" (uuid "{U(s.name,r,n[0])}"))' for n in pins)+f'(instances (project "{s.name}" (path "/{root}" (reference "{r}") (unit 1)))))')
                done=set()
                for n in pins:
                    px,py=cx+n[3],cy-n[4]; net=p['nets'].get(n[0])
                    if (px,py) in done: continue
                    done.add((px,py))
                    if net is None: body.append(f'(no_connect (at {px:.2f} {py:.2f}) (uuid "{U(s.name,r,n[0],"nc")}"))')
                    else: body.append(lab(net,px,py,{0:180,180:0,90:270,270:90}[int(n[5])],(r,n[0])))
            y+=rowh+10.16
        fb,fp_=symbol('power','PWR_FLAG'); 
        if s.flags: libs['power:PWR_FLAG']=fb.replace('(symbol "PWR_FLAG"','(symbol "power:PWR_FLAG"',1)
        for i,n in enumerate(s.flags):
            cx=q(X0+10+i*30); cy=q(y+8); r=f'#FLG{i+1:02d}'
            body.append(f'(symbol (lib_id "power:PWR_FLAG") (at {cx:.2f} {cy:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U(s.name,r)}") (property "Reference" "{r}" (at {cx} {cy} 0) (effects (font (size 1 1)) (hide yes))) (property "Value" "PWR_FLAG" (at {cx} {cy-3} 0) (effects (font (size 1 1)))) (property "Footprint" "" (at {cx} {cy} 0) (effects (font (size 1 1)) (hide yes))) (pin "1" (uuid "{U(s.name,r,1)}")) (instances (project "{s.name}" (path "/{root}" (reference "{r}") (unit 1)))))')
            body.append(lab(n,cx,cy,270,(r,1)))
        H=max(420,y+40)
        open(path,'w').write(f'(kicad_sch (version 20250114) (generator "exnihilo") (generator_version "9.0") (uuid "{root}") (paper "User" {W+40:.0f} {H:.0f}) (title_block (title "{s.title}") (company "Ex Nihilo, DH-01") (comment 1 "{s.note}"))\n(lib_symbols {chr(10).join(libs.values())})\n'+'\n'.join(body)+f'\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
def erc(sch,out):
    subprocess.run(['kicad-cli','sch','erc','--format','json','--severity-all','-o',out,sch],capture_output=True); v=[x for s in json.load(open(out))['sheets'] for x in s['violations']]; return v
