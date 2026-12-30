"""bent rod under compression: pinned eyes, true section every 1.5 mm. gives buckling factor and stress with the growing bow"""
import sys,trimesh,numpy as np; from shapely.geometry import Polygon; from shapely.ops import unary_union; from functools import reduce
def run(m,P,x0=92,zl=90,zt=392.6,yl=-24,yt=-34,E=205000,name=''):
    L=np.hypot(zt-zl,yt-yl); Z=np.arange(zl+6,zt-6,1.5)+.07; I=[];e=[];c=[];A=[]
    for z in Z:
        s=m.section(plane_origin=[x0,0,z],plane_normal=[0,0,1]); q=[Polygon(np.array(k)[:,:2]).buffer(0) for k in s.discrete if len(k)>3]; q.sort(key=lambda a:-a.area); g=reduce(lambda a,b:a.symmetric_difference(b),q)
        gs=g.geoms if hasattr(g,'geoms') else [g]; ar=sum(k.area for k in gs); cy=sum(k.area*k.centroid.y for k in gs)/ar; J=0
        for k in gs:
            for r,sg in [(k.exterior,1)]+[(r,-1) for r in k.interiors]:
                x,y=map(np.array,r.xy); y=y-cy; J+=sg*abs(((x[:-1]*y[1:]-x[1:]*y[:-1])*(y[:-1]**2+y[:-1]*y[1:]+y[1:]**2)).sum())/12
        b=g.bounds; I.append(J); A.append(ar); e.append(cy-(yl+(z-zl)/(zt-zl)*(yt-yl))); c.append(max(b[3]-cy,cy-b[1]))
    I,e,c,A=map(np.array,(I,e,c,A)); h=1.5; n=len(Z)
    K=(np.diag(np.full(n,-2.))+np.diag(np.ones(n-1),1)+np.diag(np.ones(n-1),-1))/h**2   # w'' = -P(w+e)/EI
    ev=np.linalg.eigvals(-np.diag(E*I)@K); Pc=np.min(ev.real[ev.real>0]); w=np.linalg.solve(K+np.diag(P/(E*I)),-P*e/(E*I)); M=P*(w+e); s=P/A+abs(M)*c/I; i=s.argmax()
    print(name,'buckles at %.1f kN, factor %.2f, bow %.2f mm, stress %.0f MPa at z %.0f, thinnest I %.0f at z %.0f'%(Pc/1e3,Pc/P,abs(w).max(),s.max(),Z[i],I.min(),Z[I.argmin()])); return Z,I,A,e
if __name__=='__main__':
    m=trimesh.load('limb_ank_rod_p/m.ply'); r=run(m,7000,name='new'); 
    for a in range(0,len(r[0]),14): print(*[round(float(k[a]),1) for k in r])
    sys.path.insert(0,'.'); from clash import shapes; D=shapes('built23.json'); v,f,M=D['ank_rod_p_l']; u,i=np.unique(np.round(np.asarray(v,float),4),axis=0,return_inverse=True); print(u.min(0),u.max(0)); run(trimesh.Trimesh(u,i.ravel()[np.asarray(f).reshape(-1,3)]),7000,name='old')
