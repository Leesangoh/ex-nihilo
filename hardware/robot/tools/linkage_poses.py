"""Exact poses of the rod linkages (the model page moves them with fixed ratios, which is only right near the middle). Writes one assembly with every pose side by side."""
import numpy as np,re,sys
from scipy.optimize import brentq,least_squares
P=sys.argv[1].rstrip('/')+'/'     # a copy of hardware/robot/source
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def fr(part,name):
    t=open(P+part+'.part.txt').read(); m=re.search(r'frame '+name+r' = place\(origin: \[([^\]]+)\], z: \[([^\]]+)\], x: \[([^\]]+)\]',t)
    v=lambda s:np.array([float(re.sub('[^0-9.eE+-]','',q)) for q in s.split(',')]); return [v(m[1]),v(m[2]),v(m[3])]
class T:
    def __init__(s,R=np.eye(3),c=(0,0,0),t=(0,0,0)): s.R=R; s.c=np.array(c,float); s.t=np.array(t,float)
    def p(s,x): return s.R@(np.array(x,float)-s.c)+s.c+s.t
    def f(s,F): return [s.p(F[0]),s.R@F[1],s.R@F[2]]
def linkrot(d0,d1):
    # rotation that takes the link from d0 to d1 with the least tilt of both ball joints
    d0=d0/np.linalg.norm(d0); d1=d1/np.linalg.norm(d1); v=np.cross(d0,d1); s=np.linalg.norm(v); c=d0@d1
    if s<1e-9: return np.eye(3)
    k=v/s; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+s*K+(1-c)*K@K
use=[];jo=[];n=0;rep=[]
def put(part,frame,F,off,tag):
    global n; n+=1; o=F[0]+off; g=lambda v:'['+', '.join(f'{x:.6f}' for x in v)+']'
    use.append(f'  use {tag} = part("{part}.part")'); jo.append(f'  frame w{n} = place(origin: {g(o)}, z: {g(F[1])}, x: {g(F[2])})\n  joint j{n} = fixed(w{n}, {tag}.{frame}, same_way: true)')
def tilt(R,axis): a=np.array(axis,float); return np.degrees(np.arccos(np.clip((R@a)@a,-1,1)))
def ankle(q,roll,i):
    off=np.array([260*i,0,0]); I=T(); Q=np.radians(q); r=np.radians(roll); s=f'q{i}'
    C=np.array([92,0,90.]); Rf=Rx(Q)@Ry(-r)          # roll axis is -y, turning with the pitch
    foot=T(Rf,C)
    # pitch chain
    piv=np.array([92,-10,392.6]); low=foot.p([92,-24,90]); L=np.linalg.norm(np.array([92,-34,392.6])-[92,-24,90])
    f=lambda b:np.linalg.norm(T(Rx(b),piv).p([92,-34,392.6])-low)-L; b=brentq(f,Q-.5,Q+.5); bell=T(Rx(b),piv)
    top=bell.p([92,-34,392.6]); Rr=linkrot(np.array([92,-24,90])-[92,-34,392.6],low-top); rod=T(Rr,[92,-34,392.6],top-[92,-34,392.6])
    lp=bell.p([111.4,-10,370.6]); a0=np.array([114,15,373.2]); b0=np.array([111.4,-10,370.6]); l=np.linalg.norm(a0-b0); cc=[92,15,358]
    g=lambda t:np.linalg.norm(T(Rz(t),cc).p(a0)-lp)-l; sol=[brentq(g,x,x+.02) for x in np.arange(-1.6,1.6,.02) if g(x)*g(x+.02)<0]; t=min(sol,key=lambda x:abs(x-Q)); cr=T(Rz(t),cc)
    a=cr.p(a0); base=linkrot(b0-a0,lp-a); ax=(lp-a)/np.linalg.norm(lp-a)
    def spin(w): K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return (np.eye(3)+np.sin(w)*K+(1-np.cos(w))*K@K)@base
    w=min(np.linspace(-.5,.5,201),key=lambda w:max(tilt(spin(w),[0,0,1]),tilt(spin(w),[1,0,0]))); Rl=spin(w); link=T(Rl,a0,a-a0)
    rep.append(f'pitch {q:6.1f} roll {roll:5.1f}: motor {np.degrees(t):7.2f} deg, bell {np.degrees(b):7.2f}, tilt in ball joints of the short link {tilt(Rl,[0,0,1]):.1f} and {tilt(Rl,[1,0,0]):.1f}, long rod low end {np.degrees(np.arccos(np.clip((Rr.T@Rf@np.array([1,0,0]))[0],-1,1))):.1f}')
    # roll chain
    pr=np.array([76,0,204.]); lo=foot.p([113,0,90]); L2=np.linalg.norm(np.array([97,0,204])-[113,0,90]); h=lambda b:np.linalg.norm(T(Ry(-b),pr).p([97,0,204])-lo)-L2
    s2=[brentq(h,x,x+.02) for x in np.arange(-1.2,1.2,.02) if h(x)*h(x+.02)<0]; br=min(s2,key=lambda x:abs(x-r)); bl=T(Ry(-br),pr); tp=bl.p([97,0,204]); Rk=linkrot(np.array([113,0,90])-[97,0,204],lo-tp); rk=T(Rk,[97,0,204],tp-[97,0,204])
    lp2=bl.p([76,-11,224]); A0=np.array([92,-11,224.]); B0=np.array([76,-11,224.]); cc2=[92,9,235.5]; g2=lambda t:np.linalg.norm(T(Rz(t),cc2).p(A0)-lp2)-16; s3=[brentq(g2,x,x+.02) for x in np.arange(-1.6,1.6,.02) if g2(x)*g2(x+.02)<0]; t2=min(s3,key=lambda x:abs(x+r)); c2=T(Rz(t2),cc2); A=c2.p(A0); Rq=linkrot(B0-A0,lp2-A); lk=T(Rq,A0,A-A0)
    rep.append(f'                       roll motor {np.degrees(t2):7.2f} deg, tilt short link {tilt(Rq,[0,0,1]):.1f} and {tilt(Rq,[0,1,0]):.1f}, long rod top {tilt(Rk,[0,1,0]):.1f}')
    P_=[('shin','knee_axis',I),('ank_crank_p','crank',cr),('ank_link_p','a',link),('ank_bell_p','pivot',bell),('ank_rod_p','top',rod),('ankle_post','ankle_roll',foot),('ank_crank_r','crank',c2),('ank_link_r','a',lk),('ank_bell_r','pivot',bl),('ank_rod_r','top',rk)]
    for p,fn,tr in P_: put(p,fn,tr.f(fr(p,fn)),off,p+'_'+s)
    for p,host,hf,tr in [('set_ank_p','ank_crank_p','m_out',cr),('pin_8a','ank_crank_p','pin_seat',cr),('pin_8b','ank_bell_p','link_pin',bell),('pin_10','ank_bell_p','rod_pin',bell),('pin_8c','ankle_post','pitch_pin',foot),('sph_12w','ank_crank_p','pin',cr),('sph_12w','ank_bell_p','link_pin',bell),('sph_13w','ankle_post','pitch_pin',foot),('set_ank_r','ank_crank_r','m_out',c2),('pin_6a','ank_bell_r','link_pin',bl),('pin_6a','ank_bell_r','rod_pin',bl),('sph_14','ank_crank_r','pin',c2),('sph_10','ank_bell_r','link_pin',bl),('sph_10','ank_bell_r','rod_pin',bl)]:
        put(p,'seat',tr.f(fr(host,hf)),off,f'{p}_{host[-6:]}_{hf}_{s}')
def waist(q,i):
    off=np.array([260*i,0,900.]); Q=np.radians(q); s=f'w{i}'
    # chest is held still, the waist cross turns by -q about the hip side
    c=np.array([0,0,992.]); X=T(Rx(-Q),c); lo=X.p([57.4,37.588,1005.68]); cc=np.array([46,0,1130.]); p0=np.array([57.4,23.929,1145.48]); L=np.linalg.norm(p0-[57.4,37.588,1005.68])
    g=lambda t:np.linalg.norm(T(Rx(t),cc).p(p0)-lo)-L; s1=[brentq(g,x,x+.02) for x in np.arange(-2.6013,2.6,.02) if g(x)*g(x+.02)<0]
    if not s1: rep.append(f'waist {q}: cannot be reached'); return
    t=min(s1,key=lambda x:abs(x+1.53*Q)); K=T(Rx(t),cc); tp=K.p(p0); d0=np.array([57.4,37.588,1005.68])-p0; d1=lo-tp; al=np.arctan2(d1[2],d1[1])-np.arctan2(d0[2],d0[1]); rod=T(Rx(al),p0,tp-p0)
    lev=abs(np.cross(d1/np.linalg.norm(d1),tp-cc)[0]); rep.append(f'waist {q:6.1f}: motor {np.degrees(t):7.2f} deg, lever of the crank {lev:.1f} mm')
    for p,fn,tr in [('waist_cross','pitch',X),('waist_crank','crank',K),('waist_rod','top',rod),('torso','pitch',T())]: put(p,fn,tr.f(fr(p,fn)),off,p+'_'+s)
    z4=lambda F,d:[F[0]+F[1]*d,F[1],-F[2]]
    for host,hf,tr in [('waist_crank','pin',K),('waist_cross','rod_pin',X)]:
        F=tr.f(fr(host,hf)); put('rod_cap_16','seat',z4(F,4.1),off,f'cap_{host[-5:]}_{s}'); put('csk_m4x12','seat',z4(F,5.4),off,f'scr_{host[-5:]}_{s}')
A=[(-40,0),(-28,0),(-15,0),(0,0),(10,0),(18,0),(27,0),(35,0),(0,-20),(0,20),(-20,-20),(-20,20),(20,20),(20,-20)]
for i,(q,r) in enumerate(A): ankle(q,r,i)
for i,q in enumerate([-20,-10,0,15,30,45,60]): waist(q,i)
open(P+'mech.asm.txt','w').write('partdown 2\nassembly "mech" {\n'+'\n'.join(use+jo)+'\n}\n'); print('\n'.join(rep)); print(n)
