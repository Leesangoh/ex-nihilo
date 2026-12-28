"""round 5 outline: rows (z, cx, cy, half width, front, back, q)"""
import numpy as np, sys
sys.path.insert(0,'WORK/cadgen')
from body import CS,C2,M,ring,mesh,FOOT,HEAD,lift
HX=92
LEG=CS([(912,14,0,12.5,14,16,.0),(897,14.5,0,21,29,45,.02),(876,12,0,30.5,43,70,.05),(850,7.5,0,38.5,54.5,84,.08),(815,3.5,0,46,62,88,.14),(775,1.5,0,51,65.5,86,.2),(730,0,0,57,67.8,82,0.27),(690,-1.5,0,59.5,69.3,81.5,0.4),(650,-1.4,0,60.2,69.2,80.5,0.45),(605,-2.1,0,57.5,64.8,70,0.37),(560,-3.1,0,51.7,57.8,58.5,0.3),(510,-4.7,0,45.9,49.8,48.5,0.22),(460,-4.9,0,42.7,44,42.5,0.12),(420,-3.8,0,42.8,42.2,43.6,0.1),(385,-1.15,0,44.35,41.6,52,0.11),(345,0.2,0,46.2,41.4,59.5,0.13),(305,0.6,0,45,41,59,.13),(262,0.4,0,39.6,39.8,49.5,.11),(215,0,0,33.2,38,37.5,.08),(165,0,0,28.6,36,30,.07),(125,0,0,27,34.6,28.6,.05),(70,0,0,28.8,35,31,.05)])
def leg(z): r=LEG.at(z); r[0]+=HX; return r
ARM=C2(200,1290,56.3,1345.8,[(1290,200,0,56.3,56.3,56.3,.01),(1252,202.4,0,51.8,53.4,54,.04),(1205,202.4,0,44.7,46,48,.08),(1155,201.2,0,38.6,39,41.8,.10),(1110,200.4,0,36.6,36.4,39.4,.10),(1066,199.8,0,31.2,30.6,34,.10),(1022,199.8,0,30,29,31.6,.10),(984,200.6,0,36.4,35.8,36.2,.10),(948,201,0,38.2,38.6,37.4,.10),(900,200.4,0,33,33.4,32.8,.10),(855,200.1,0,28.2,28.4,28.2,.07),(830,200,0,26.6,26.7,26.6,.06),(800,200,0,23.4,23.2,23,.06),(765,200,0,21.2,20.4,20.4,.06)])
WAIST=97.5
def torso(wa):
    k=lambda full,thin: round(thin+(full-thin)*(wa-80)/17.5,2)
    return CS([(1378,0,0,50,47,50,.03),(1368,0,0,63,52,57,.05),(1357,0,0,89,59,67,.08),(1348,0,0,121,67,76,.11),(1339,0,0,152,74,83,.13),(1330,0,0,170,80,87,.13),(1312,0,0,181,87,92,.14),(1290,0,0,183,93.5,96,.15),(1266,0,0,176,97.5,97,.17),(1246,0,0,162,98.5,96,.18),(1226,0,0,147.5,98.5,94.5,.18),(1204,0,0,136.5,97.5,92.5,.17),(1172,0,0,126,95,90,.15),(1135,0,0,k(117,115),91,87,.13),(1090,0,0,k(108,102),86,84,.12),(1045,0,0,k(101.5,90.5),81.5,82,.11),(1000,0,0,k(98,82),78,81,.10),(968,0,0,k(97.5,80),77,81.5,.09),(940,0,0,k(99,82),76.5,82.5,.09),(915,0,0,k(103,90),76,84,.09),(890,0,0,k(109.5,103),75,86,.10),(860,0,0,118.5,72.5,87,.11),(830,0,0,127,68,85,.12),(800,0,0,121,59,74,.10),(780,0,0,92,46,58,.06),(766,0,0,56,30,38,.03)])
TOR=torso(WAIST); SX=180
NECK=CS([(1350,0,0,46,45,45,.02),(1372,0,-1,43,42,42.5,.02),(1390,0,-4,38,37.5,38,.02),(1408,0,-7,36,36,36,.02),(1430,0,-10.5,36,36.5,36,.02),(1450,0,-13,37,37,37,.02)])
L=np.linspace
def grid(rowf,zs,n=240):
    R=[ring(r,n) for r in rowf(zs)]; return np.array(R)
def tri(G):
    m,n,_=G.shape; i=np.arange(m-1)[:,None]*n; j=np.arange(n); a=(i+j).ravel(); b=(i+(j+1)%n).ravel()
    return G.reshape(-1,3),np.concatenate([np.stack([a,b,a+n],1),np.stack([b,b+n,a+n],1)])
W,D,C='#EFEBE4','#34373B','#BC7A40'
from rend import hexc
def two(G,white,off=3.0):
    """offset the white region outwards and colour it"""
    V,T=tri(G); c=V[T].mean(1); w=white(c)
    # per vertex normals (radial from ring centre)
    m,n,_=G.shape; ctr=G.mean(1,keepdims=True); N=np.cross(np.roll(G,-1,1)-np.roll(G,1,1),np.gradient(G,axis=0)); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    s=np.sign((N*(G-ctr)).sum(2,keepdims=True)); N*=s; Vo=(G+off*N).reshape(-1,3)
    col=np.where(w[:,None],hexc(W),hexc(D))
    A=(Vo,T[w],np.tile(hexc(W),(w.sum(),1))); B=(V,T,np.tile(hexc(D),(len(T),1)))
    return [A,B]
from scipy.interpolate import PchipInterpolator as PI
def curve(pts): p=np.array(sorted(pts),float); f=PI(p[:,0],p[:,1]); return lambda s:f(np.clip(s,p[0,0],p[-1,0]))
# thigh leaf in the front view: inner edge x' as a function of z
leaf_in=curve([(585,-82),(640,-54),(700,-34),(770,-10),(835,12),(885,25),(908,28)])
leaf_back=curve([(440,30),(520,22),(620,20),(720,22),(800,22),(860,14),(905,2)])
leaf_front=curve([(800,-90),(850,-60),(885,-32),(908,0)])
def thigh_white(c):
    x=c[:,0]-HX; y,z=c[:,1],c[:,2]
    return (z>460-.62*np.maximum(0,-y)+1.3*np.maximum(0,y))&(x>leaf_in(z))&(y<leaf_back(z))&(y>np.where(z>800,leaf_front(z),-99))
shin_back=curve([(80,60),(130,40),(200,22),(300,14),(400,16),(450,10)])
def shin_white(c):
    y,z=c[:,1],c[:,2]; return (z<456-.62*np.maximum(0,-y)-1.3*np.maximum(0,y))&(z>97)&(y<shin_back(z))
ch_side=curve([(1080,78),(1106,91),(1152,106),(1197,117.5),(1235,134),(1256,152),(1345,156)])
def chest_white(c):
    x,y,z=np.abs(c[:,0]),c[:,1],c[:,2]
    hem=1084+34*(1-np.minimum(x/84,1)**2); neck=np.where(y<0,1356+.30*x,1366+.1*x)
    return (z>hem)&(x<ch_side(z))&(z<neck)
def arm_white(c):
    x=c[:,0]-200; y,z=c[:,1],c[:,2]
    e=curve([(1040,-13),(1100,-17),(1170,-21),(1225,-24),(1245,-26)])
    return (z>1020+1.5*np.maximum(0,-y)-.6*np.maximum(0,y))&(((z<1240)&(x>e(z)))|((z>=1240)&(x>-26)))
def fore_white(c):
    x=c[:,0]-200; y,z=c[:,1],c[:,2]
    e=curve([(780,-10),(850,-14),(950,-19),(1000,-16)])
    return (z<1017-1.5*np.maximum(0,-y)-.6*np.maximum(0,y))&(z>786)&(x>e(z))
def items():
    it=[]
    legr=lambda zs:[[z]+leg(z) for z in zs]
    def add(l,mir=True,dx=0):
        for V,T,c in l:
            V=V+[dx,0,0]
            it.append((V,T,c)); 
            if mir: it.append((V*[-1,1,1],T[:,::-1],c))
    add(two(grid(legr,L(911,440,240)),thigh_white)); add(two(grid(legr,L(470,76,200)),shin_white))
    add(two(grid(ARM.rows,np.r_[L(1343.2,1292,30),L(1290,1005,150)]),arm_white,2.4),dx=SX-200); add(two(grid(ARM.rows,L(1030,768,140)),fore_white,2.4),dx=SX-200)
    G=grid(TOR.rows,L(1378,766,300),360); G[:,:,0]=np.clip(G[:,:,0],-152,152); add(two(G,chest_white),False)
    add([(*mesh(NECK.rows(L(1450,1352,30))),np.tile(hexc(D),(2*72*30,1))[:2*72*29+144])],False)
    V,T=mesh(HEAD.rows(L(1600,1400,60))); V=V*[.93,.97,1]+[0,-9,0]; add([(V,T,np.tile(hexc(W),(len(T),1)))],False)
    fr=[[r[0],r[1]-8,r[2],r[3]*.93,r[2]+8,r[5],r[6]] for r in FOOT.rows(L(66,-167,60))]
    V,T=mesh(fr,axis='y'); V[:,2]=np.maximum(V[:,2],0); c=np.where(V[T].mean(1)[:,2:3]>12,hexc(W),hexc(D)); add([(V,T,c)])
    def sph(c,r,col):
        zs=[c[2]+r*np.cos(a) for a in L(.02,np.pi-.02,30)]; V,T=mesh([(z,c[0],c[1])+(np.sqrt(max(r*r-(z-c[2])**2,.01)),)*3+(0,) for z in zs]); return (V,T,np.tile(hexc(col),(len(T),1)))
    add([sph((HX,0,90),29,D),sph((SX,0,770),20,D)])
    V,T=mesh([(760,200,0,15,12,12,.1),(735,200,0,28,14,14,.2),(700,200,0,36,14,14,.2),(660,200,0,37,12,12,.2),(600,200,0,33,9,9,.2),(582,200,0,26,7,7,.2)]); a=np.radians(75); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); V=(V-[200,0,0])@R.T+[200,0,0]
    add([(V,T,np.tile(hexc(W),(len(T),1)))],dx=SX-200)
    return it
if __name__=='__main__':
    from rend import render,corner_normals
    from PIL import Image
    ims=[]
    for w in(80,97.5):
        TOR=torso(w); it=[(V,T,c,corner_normals(V,T)) for V,T,c in items()]
        ims+=[render(it,v,(330,700),flat=True) for v in('front','left','iso')]
    ims2=[render(it,v,(560,1200)) for v in('front','left','iso','isoback')]
    for I,p in((ims,'/tmp/p_flat.png'),(ims2,'/tmp/p.png')):
        o=Image.new('RGB',(sum(i.width for i in I),I[0].height)); x=0
        for i in I: o.paste(i,(x,0)); x+=i.width
        o.save(p)
