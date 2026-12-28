"""New layout: both gear stages inside the stator, drive board as a ring at the front. All estimates."""
import numpy as np, math as m
ZE,ZH=189.8,2.49; rho=1.72e-8*(1+.0039*80)
def motor(Rg,L,hs,Ns,p,hm,g=.5,tip=1.3,yoke=2.5,twf=.44):
    k=p/(Rg+1.); B1=1.235*4/m.pi*m.sin(m.radians(.88*90))*m.sinh(k*hm)/m.sinh(k*(hm+g+.1))
    Ro=Rg-tip; Ri=Ro-hs; tp=2*m.pi*Rg/Ns; tw=twf*tp
    A=max(0,m.pi*(Ro**2-Ri**2)-Ns*tw*hs); Acu=.45*A; et=.5*tp*.75+2.2
    lt=L+m.pi*.5*tp*.55*1.2+2
    Km=.785*.933*B1*Rg*L*1e-6/m.sqrt(2)*m.sqrt(Acu*1e-6/(rho*lt*1e-3))
    return dict(B1=B1,Km=Km,mcu=Acu*lt*8.96e-6,Ri=Ri-yoke,et=et,Acu=Acu,lt=lt,cap=46e3*min(1,hs/9.2)**.5*2*m.pi*(Rg/1e3)**2*L/1e3)
def mesh(T,zs,zp,mod,b,n):
    F=T/(zs*mod/2/1000)/n*(1.25 if n<5 else 1.4); u=zp/zs
    return F/(b*mod*(.484-2.87/zs)), ZE*ZH*m.sqrt(F/(b*zs*mod)*(u+1)/u)/m.sqrt(1.1)
def Tcap(zs,zp,mod,b,n,i,C=1500,B=500):
    bn,cn=mesh(100/i/.97,zs,zp,mod,b,n); return min(100*B/bn,100*(C/cn)**2)
def fits(zs,zp,n): return m.sin(m.pi/n)*(zs+zp)>zp+2.35
def stages(zr,ns=(3,4,5),zmin=17):
    for zs in range(zmin,zr//2):
        if (zr-zs)%2: continue
        zp=(zr-zs)//2
        if zp<13: continue
        for n in ns:
            if (zr+zs)%n==0 and fits(zs,zp,n): yield zs,zp,n,1+zr/zs
MODS=(.5,.6,.8)
def scan(D,H,wall,clear,iron,Ns,p,front,rear,brg,need,ear=0,C=1500,plate2=3.,limb=.04):
    out=[]
    R=D/2-ear-wall-clear-iron
    for hm in (2.0,2.4,2.8,3.2):
        Rg=R-hm-.5
        for hs in np.arange(3,9.1,.5):
            yoke=max(1.8,Rg*2*m.pi/Ns*.44*.55)
            for mod in MODS:
                q=motor(Rg,10,hs,Ns,p,hm,yoke=yoke)
                Rring=q['Ri']-2.0; zr=int((Rring-1.6-1.25*mod)*2/mod)
                for z in (zr,zr-1,zr-2):
                    L=H-rear-front-2*q['et']
                    if L<5: continue
                    Q=motor(Rg,L,hs,Ns,p,hm,yoke=yoke)
                    Lin=H-(rear+3.5)-brg-2.5-(.5+.5+2.8+.5+plate2+.5+.5)
                    for b1 in (5,6,7,8,9,10):
                        b2=Lin-b1
                        if b2<6: continue
                        for s2 in stages(z):
                            c2=Tcap(s2[0],s2[1],mod,b2,s2[2],s2[3],C)
                            if c2<need[0]: continue
                            for s1 in stages(z,(3,4)):
                                N=s1[3]*s2[3]; c1=Tcap(s1[0],s1[1],mod,b1,s1[2],s1[3],C)*s2[3]*.97
                                c=min(c1,c2); e=.941
                                t3=min(c,min(Q['cap'],Q['Km']*m.sqrt(Q['mcu']*385*70/3))*N*e)
                                t10=min(c,min(Q['cap'],Q['Km']*m.sqrt(Q['mcu']*385*70/10))*N*e)
                                A=2*m.pi*(D/2e3)**2+m.pi*D*H*1e-6+limb; rw=.35*(122*92)/(D*H);Pf=12*(D*H*D/(122*92*122))
                                x=95/(1/(A*11)+rw)-Pf*(1/(A*11))/(1/(A*11)+rw); tc=min(c/1.6,Q['Km']*m.sqrt(max(x,0))*N*e)
                                sc=min(t3/need[0],t10/need[1])
                                out.append((round(sc,3),dict(D=D,H=H,Rg=round(Rg,1),hm=hm,hs=hs,L=round(L,1),yoke=round(yoke,1),mod=mod,zr=z,s1=s1[:3],s2=s2[:3],N=round(N,2),b1=b1,b2=round(b2,1),t3=round(t3),t10=round(t10),tc=round(tc),c1=round(c1),c2=round(c2),Rring=round(Rring,1),fel8=round(p*N*8/6.283))))
    out.sort(key=lambda a:-a[0]); return out
if __name__=='__main__':
    for nm,a in {
     'F124x45':dict(D=124,H=45,wall=2,clear=1.1,iron=1.8,Ns=36,p=21,front=9.6,rear=6.4,brg=10.5,need=(208,139),ear=4),
     'F124x48':dict(D=124,H=48,wall=2,clear=1.1,iron=1.8,Ns=36,p=21,front=9.6,rear=6.4,brg=10.5,need=(208,139),ear=4),
     'M84x64':dict(D=84,H=64,wall=1.6,clear=.9,iron=1.5,Ns=24,p=14,front=9.6,rear=6,brg=10.5,need=(150,100),ear=2.5),
     'M86x66':dict(D=86,H=66,wall=1.6,clear=.9,iron=1.5,Ns=24,p=14,front=9.6,rear=6,brg=10.5,need=(150,100),ear=2.5),
     'M88x68':dict(D=88,H=68,wall=1.6,clear=.9,iron=1.5,Ns=24,p=14,front=9.6,rear=6,brg=10.5,need=(150,100),ear=2.5),
     'S66x56':dict(D=66,H=56,wall=1.5,clear=.8,iron=1.3,Ns=24,p=14,front=9.,rear=5.5,brg=8.,need=(47,31),ear=2),
     'S66x50':dict(D=66,H=50,wall=1.5,clear=.8,iron=1.3,Ns=24,p=14,front=9.,rear=5.5,brg=8.,need=(47,31),ear=2),
     'XS54x46':dict(D=54,H=46,wall=1.4,clear=.7,iron=1.2,Ns=12,p=7,front=8.,rear=5,brg=7,need=(8.5,6),ear=2),
     'XS50x40':dict(D=50,H=40,wall=1.4,clear=.7,iron=1.2,Ns=12,p=7,front=8.,rear=5,brg=7,need=(8.5,6),ear=2)}.items():
        r=scan(**a); print(nm,len(r)); 
        for x in r[:4]: print('  ',x)
