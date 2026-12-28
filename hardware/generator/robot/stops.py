"""묶음 C: 관절 고무 멈춤. python3 stops.py  makes the pad parts and edits the host parts; writes tmp7/stops.json"""
from autopad import *
from shapely.geometry import LineString
import shutil
PJ='WORK/cad-5931/project/'; BK='WORK/tmp7/before_c/'
HOSTS='abdomen pelvis hip_ring_l hip_ring_r hip_cup hip_yaw_tube thigh upper_arm arm_top torso waist_crank pelvis_knit waist_knit hip_knit'.split()
if not os.path.isdir(BK): os.makedirs(BK)
for h in HOSTS:
    if not os.path.exists(BK+h+'.part.txt'): shutil.copy(PJ+h+'.part.txt',BK)
if not os.path.exists(BK+'main.asm.txt'): shutil.copy(PJ+'main.asm.txt',BK)
Pg=Polygon; E0={'95A':60.,'75D':230.}
def ann(P,r0,r1,a0,a1,n=40):
    t=np.radians(np.linspace(a0,a1,n)); return Pg([(P[0]+r1*np.cos(x),P[1]+r1*np.sin(x)) for x in t]+[(P[0]+r0*np.cos(x),P[1]+r0*np.sin(x)) for x in t[::-1]])
OUT={}; PADS={}; EDIT={}
def info(name,j,side,g,length,face_len,t,lever,ns=1,grade='95A',note=''):
    """g pad polygon; face_len contact length mm, t thickness mm (along the push), lever mm"""
    A=face_len*length*ns; S=A/ns/(2*(face_len+length)*t); Ec=E0[grade]*(1+2*S*S); k=Ec*A/t*lever**2/1000  # N mm/rad ->N m/rad
    OUT[name]=dict(joint=j,limit=F.LIM[j][side],area=round(A),thick=round(t,1),lever=round(lever,1),Ec=round(Ec),k_Nm_per_deg=round(k*np.pi/180,1),grade=grade,note=note)
def emit(part,axis,poly_,a0,a1,name,dx=0):
    """axis 0: sketch on yz(x), 1: xz (y=-v), 2: xy"""
    p=affinity.translate(poly_,dx if axis!=0 else 0,0)
    if axis==0: pl,d=f'yz({a0+dx:.2f})',a1-a0
    elif axis==1: pl,d=f'xz({-a1:.2f})',a1-a0
    else: pl,d=f'xy({a0:.2f})',a1-a0
    PADS.setdefault(part,[]).append(f'  sketch {name}_plan on {pl} {{ outline = polygon({pts(p)}) }}\n  {name} = extrude({name}_plan, {d:.2f})\n')
def cutout(host,axis,poly_,a0,a1,name,dx=0,add=False,why=''):
    p=affinity.translate(poly_,dx if axis!=0 else 0,0)
    if add: pl={0:f'yz({a0+dx:.2f})',1:f'xz({-a1:.2f})',2:f'xy({a0:.2f})'}[axis]
    else:   pl={0:f'yz({a1+dx:.2f})',1:f'xz({-a0:.2f})',2:f'xy({a1:.2f})'}[axis]
    s=(f'  // {why}\n' if why else '')+f'  sketch {name}_plan on {pl} {{ outline = polygon({pts(p)}) }}\n'+(f'  {name} = extrude({name}_plan, {a1-a0:.2f})\n' if add else f'  {name} = cut({name}_plan, depth: {a1-a0:.2f})\n')
    EDIT.setdefault(host,[]).append(s)
def wedge(j,e,name,part,host,mv,fx,slabs,region,pocket=None,lever=None,face=None,t=None,dx=0,inv=False,**kw):
    A=int(np.argmax(np.abs(F.J[j][1]))); polys=[]
    for i,s in enumerate(slabs):
        q,M,X,P=pad(j,e,mv,fx,s,region,pocket=pocket,host=host,**kw)
        if not q: print('NO ROOM',name,s); continue
        g=q[0]; polys.append(g); emit(part,A,g,s[0],s[1],f'{name}{chr(97+i) if len(slabs)>1 else ""}',dx)
        print(name,s,round(g.area),[round(v,1) for v in g.bounds])
    return polys,(polys and P)
LG='left_'
exec(open('WORK/cadgen/stops_cfg.py').read())
def write():
    for h in HOSTS:
        t=open(BK+h+'.part.txt').read()
        for s in EDIT.get(h,[]):
            i=t.rindex('}'); t=t[:i]+s+t[i:]
        open(PJ+h+'.part.txt','w').write(t)
    for p,(ko,desc) in META.items():
        if p not in PADS: continue
        open(PJ+p+'.part.txt','w').write(f'''partdown 2
part "{ko}" {{
  material "polyurethane {'75D' if p.endswith('_f') else '95A'}" (density: 0.0012 g/mm3)
  color "#D9822B"
  made by mold then glue
  // why: {desc}
'''+''.join(PADS[p])+'  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])\n}\n')
    json.dump(OUT,open('WORK/tmp7/stops.json','w'),indent=1,ensure_ascii=False)
write()
def asm():
    a=open(BK+'main.asm.txt').read()
    u=[f'  use {p} = part("{p}.part")' for p in('stop_waist','stop_yaw','stop_bend')]+[f'  use {p}_{s} = part("{p}.part"{", mirror: yz" if s=="r" else ""})' for p in('stop_hip','stop_cup','stop_knee','stop_knee_f','stop_elbow','stop_elbow_f') for s in 'lr']
    host={'stop_waist':'abdomen','stop_yaw':'pelvis','stop_bend':'torso'}; two={'stop_hip':'pelvis','stop_cup':'hip_cup_%s','stop_knee':'thigh_%s','stop_knee_f':'thigh_%s','stop_elbow':'upper_arm_%s','stop_elbow_f':'upper_arm_%s'}
    def fit(h,p):
        f=FILE[h]; t=open(PJ+f+'.txt').read() if os.path.exists(PJ+f+'.txt') else ''
        fr='frame stop_fit = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])'
        if 'frame stop_fit' not in t: i=t.rindex('}'); open(PJ+f+'.txt','w').write(t[:i]+'  '+fr+'\n'+t[i:])
        return f'  joint {p}_fit = fixed({h}.stop_fit, {p}.o, same_way: true)'
    j=['  // 관절 끝의 고무 멈춤']+[fit(h,p) for p,h in host.items()]+[fit(h%s if '%' in h else h,f'{p}_{s}') for p,h in two.items() for s in 'lr']
    k=a.index('  use wr_ring = part('); a=a[:k]+'\n'.join(u)+'\n'+a[k:]; i=a.index('  joint left_wrist_xs_ring'); a=a[:i]+'\n'.join(j)+'\n'+a[i:]
    open(PJ+'main.asm.txt','w').write(a)
asm()
