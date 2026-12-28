"""outer look pass: rewrites only the covers changed on 26 Dec, after gen5/asm5/dens. usage: look6.py [folder] [names...]"""
import sys,os,re
OUT=sys.argv[1] if len(sys.argv)>1 else 'WORK/cad-5931/project/'; ONLY=set(sys.argv[2:])
_t='WORK/gt/tmpP/'
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open('WORK/cadgen/gen5.py').read().replace("P='WORK/cad-5931/project/'",f"P='{_t}'"),'gen5','exec'))
P=OUT; _part=part
TPU='"TPU" (density: 0.0012 g/mm3)'; KNM='made by injection_mold then "knit cover"'; KNO=['made by print, material "TPU" (density: 0.0012 g/mm3)']
def part(fn,*a,**k):
    if ONLY and fn not in ONLY: return
    _part(fn,*a,**k); f=P+fn+'.part.txt'; s=open(f).read(); s=re.sub(r'density: ([\d.]+) kg/m3',lambda m:'density: %.10g g/mm3'%(float(m[1])/1e6),s); open(f,'w').write(s)
# ---------- 1. head and neck
if not ONLY or 'head_b' in ONLY:
    import head6; head6.write(OUT)
NR=NECK.rows([1353,1367,1380,1395,1412]); q=.02
NR=[list(r) for r in NR]+[[1427,0,-8.8,35.8,35.2,37.2,q],[1440,0,-8.2,36.2,35.6,39,q],[1451,0,-6.6,38.2,36.6,42.4,q],[1461,0,-4,41,39,45.5,q],[1469,0,-2,43.2,41.6,45.6,q]]
part('neck','목',shell('knit',NR,cm='앞으로 살짝 기울고, 위쪽은 머리 안으로 들어가는 목')+bore('motor_room','z','[0, 0]',25,1350,1369.4,'목 회전 액추에이터 자리')+cab('z',(0,0),23,1352,1366)+fz('neck',[0,0,1380]),TPU,G,80,KNM,KNO)
exec(open('WORK/cadgen/look6b.py').read()) if os.path.exists('WORK/cadgen/look6b.py') else None
