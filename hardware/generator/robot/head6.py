"""calm head: head_b, head_b_glass, head_b_blade (ear band). Writes into the folder given (default the project)"""
import sys,numpy as np
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
from scipy.ndimage import gaussian_filter1d as gf
Z0,ZT=1406.,1600.; H_=ZT-Z0; hh=np.linspace(0,H_,777)
# height above the chin
W=[(0,9),(1.2,15),(3.5,21),(7,26.5),(13,33),(22,40),(36,47.5),(54,54),(75,59),(98,62.3),(118,63.6),(132,63.2),(146,60.4),(158,56.6),(168,51.2),(177,43.2),(185,32.4),(190.5,20.5),(193,11),(H_,4)]
F=[(0,-62),(1.2,-67.5),(3.5,-72),(7,-75.8),(13,-79.5),(22,-83),(36,-86.6),(54,-89.6),(75,-91.6),(98,-92.2),(118,-91.3),(132,-88.8),(146,-83.2),(158,-75),(168,-65),(177,-52.5),(185,-37),(190.5,-21),(193,-10),(H_,-3)]
C=[(0,-50),(7,-50),(22,-49),(36,-46),(54,-41),(75,-34),(98,-28),(118,-24),(140,-19),(160,-12),(177,-4),(190,4),(H_,7)]
B=[(0,30),(22,37),(36,40),(40,43.5),(44,49),(49,54.6),(56,60.4),(63,65),(74,70.5),(89,77.5),(104,82.3),(122,84.6),(137,83.6),(152,78.6),(164,71),(175,60),(184,46),(190,32),(193,21),(H_,15)]
def curve(p,sm=4,end=6):
    g=PC(*zip(*p))(hh); s=gf(g,sm/.25,mode='nearest'); w=np.clip(np.minimum(hh-3,H_-12-hh)/end,0,1); return s*w+g*(1-w)
PR={k:curve(v) for k,v in dict(W=W,F=F,C=C,B=B).items()}
at=lambda k,h:np.interp(h,hh,PR[k])
nf=lambda h:np.interp(h,[0,12,50,110,150,180],[2.0,2.05,2.25,2.42,2.3,2.05]); nr=lambda h:np.interp(h,[0,60,120,170,190],[2.2,2.3,2.3,2.15,2.0])
def sect(h,d=0,n=57):
    """closed ring from the back centre, evenly spaced; d>0 is smaller all round"""
    w,f,c,b=at('W',h)-d,at('F',h)+d,at('C',h),at('B',h)-d; t=np.linspace(np.pi/2,np.pi/2+2*np.pi,2401); co,s=np.cos(t),np.sin(t)
    e=np.where(s<0,2/nf(h),2/nr(h)); x=w*np.sign(co)*np.abs(co)**e; y=c+np.where(s<0,c-f,b-c)*np.sign(s)*np.abs(s)**e
    L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; q=np.linspace(0,L[-1],n); x,y=np.interp(q,L,x),np.interp(q,L,y); m=(n-1)//2; x=(x-x[::-1])/2; y=(y+y[::-1])/2; x[0]=x[-1]=x[m]=0
    return np.c_[x,y,np.full(n,Z0+h)]
HS=[0,1.2,3.5,7,13,22,32,38,43,49,57,67,78,90,105,118,130,141,151,160,168,175,181,186,190,192.5,H_]
r2=lambda v:('%.2f'%v).rstrip('0').rstrip('.') if abs(v)>.004 else '0'
pt=lambda p:'['+', '.join(r2(c) for c in p)+']'
def curves(name,X): return f"  let {name}_curves = [\n    "+",\n    ".join('['+', '.join(pt(p) for p in ring)+']' for ring in X)+"\n  ]\n"
# glass outline: share of the head's half width at each height, as seen from the front
HC,LO,UP,PL,PU,FM=96.,73.,67.,2.6,2.6,.985
def fr(h): 
    u=(h-HC)/(LO if h<HC else UP); p=PL if h<HC else PU; return FM*max(0,1-abs(u)**p)**(1/p)
def edge(h,g=0):
    f=fr(h); n=nf(h); c=at('C',h); return c-(c-at('F',h))*(1-f**n)**(1/n)
def outline(e=0,n=26):
    a=np.linspace(-np.pi/2,np.pi/2,241); hs=np.where(a<0,HC+LO*np.sign(np.sin(a))*np.abs(np.sin(a))**.9,HC+UP*np.abs(np.sin(a))**.9); hs=np.clip(hs,HC-LO+.02,HC+UP-.02); q=np.c_[[edge(h) for h in hs],hs]
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,t[-1],600); q=np.c_[np.interp(u,t,q[:,0]),np.interp(u,t,q[:,1])]; w=np.clip(np.minimum(u,t[-1]-u)/8,0,1)[:,None]; q=q*(1-w)+w*np.c_[gf(q[:,0],6),gf(q[:,1],6)]; q[0]=[at('F',q[0,1])-.6,q[0,1]-.02]; q[-1]=[at('F',q[-1,1])-.6,q[-1,1]+.02]
    if e: g=np.gradient(q,axis=0); m=np.c_[-g[:,1],g[:,0]]; m/=np.linalg.norm(m,axis=1,keepdims=True); q=q-m*e
    return q[np.unique(np.linspace(0,599,n).astype(int))]
def region(name,q,cm):
    S=', '.join(pt((y,h+Z0)) for y,h in q[1:]); a,b=q[0],q[-1]
    return f"  // {cm}\n  sketch {name}_plan on yz {{ outline = path([-140, {r2(a[1]+Z0)}], line({pt((a[0],a[1]+Z0))}), spline([{S}]), line([-140, {r2(b[1]+Z0)}])) }}\n"
JAW=[(-58,-.5),(-50,2.2),(-38,10),(-20,24.5),(-2,38),(12,46.3),(26,50.6),(40,51.2),(56,48.5),(100,41)]
NECKF='  frame neck_axis = place(origin: [0, 0, 1380], z: [0, 0, 1], x: [0, -1, 0])\n'
EAR="slot(from: [14, 1478], to: [22, 1530], width: %s)"
def write(P):
    def w(fn,title,mat,color,made,mass,body): open(P+fn+'.part.txt','w').write(f'partdown 2\npart "{title}" {{\n  material {mat}\n  color "{color}"\n  mass {mass} g\n  {made}\n{body}{NECKF}}}\n')
    base="  // 머리 겉면, 턱에서 정수리까지 모서리 없이 이어집니다\n"+curves('head',[sect(h) for h in HS])+"  head = sew([head_curves])\n"
    jl=[(y,h+Z0) for y,h in JAW]
    s=base+region('opening',outline(.8),'앞유리가 들어가는 자리, 틈이 어디서나 같습니다')+"  opening = cut(opening_plan)\n"
    s+=f"  // 옆 마이크 띠가 들어가는 자리\n  sketch slot_plan on yz {{ outline = {EAR%8} }}\n  slot = cut(slot_plan)\n"
    hin=[9,16,25,36,48,62,76,91,105,118,130,141,151,160,168,175,181,186]
    s+="  // 유리와 마이크 띠 뒤의 안쪽 틀\n"+curves('inner',[sect(h,4) for h in hin])+'  inner = sew([inner_curves])\n  color inner "#24272B"\n'
    s+=f"  // 턱 끝에서 귀 뒤로 올라가는 턱선\n  sketch jaw_plan on yz {{ outline = path([-140, 1390], line([-140, {Z0-.5}]), line([-58, {Z0-.5}]), spline([{', '.join(pt(p) for p in jl[1:])}, [130, 1442]]), line([130, 1390])) }}\n  jaw = cut(jaw_plan)\n"
    s+='  // 목이 들어가 고개를 돌리는 자리\n  sketch neck_room_plan on xy(1472) { outline = circle(r: 45.5) }\n  neck_room = cut(neck_room_plan, depth: 90)\n  color neck_room "#24272B"\n'
    s+="  // 거리 측정용 카메라 두 대가 들어가는 방\n  sketch camera_room_plan on xz(130) { rooms = repeat(rect(25, 25, center: [0, 1512], corner: 2), at: [[-30, 0], [30, 0]]) }\n  camera_room = cut(camera_room_plan, depth: 87)\n"
    w('head_b','머리','"PA12"','#F3EFE8','made by injection_mold then coat\n  or made by print(process: "SLS"), material "PA12"',520,s)
    inn="  // 유리 안쪽 면\n"+curves('back',[sect(h,3) for h in [4,8,14,22,33,46,60,75,90,105,118,130,141,151,160,168,175,181]])+"  back = cut(sew: [back_curves])\n"
    w('head_b_glass','앞유리','"Polycarbonate" (density: 0.0012 g/mm3)','#0B0D10','made by thermoform then coat\n  or made by injection_mold',70,base+region('window',outline(0),'유리의 테두리')+"  window = cut(window_plan, outside: true)\n"+inn)
    w('head_b_blade','옆 마이크 띠','"PC-ABS" (density: 0.00115 g/mm3)','#3A3E43','made by injection_mold then coat\n  or made by print(process: "SLS"), material "PA12"',9,base+f"  // 귀 자리의 가는 띠\n  sketch panel_plan on yz {{ outline = {EAR%7} }}\n  panel = cut(panel_plan, outside: true)\n  side = cut(below: yz(0))\n"+inn)
if __name__=='__main__': write(sys.argv[1] if len(sys.argv)>1 else 'WORK/cad-5931/project/')
