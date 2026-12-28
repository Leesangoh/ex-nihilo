
"""Actuator size model: what torque fits in a cylinder D x H (mm). Estimates only, nothing measured.
Same motor, gear and heat formulas as actuator_L_calc.py, made general. Calibrated so that 122 x 92 gives the knee unit back."""
import numpy as np, itertools, json
rho=1.72e-8*(1+.0039*80); ZE,ZH=189.8,2.49
ETA={1:.97,2:.941}
def pack(D,H,lay):
    """fixed lengths and walls that are not motor or gear (A = assumption, scaled from the knee drawing)"""
    s=(D/122)**.5
    wall=2+3.5*s*(D/122)**.5                    # shell, clearance, magnet back iron, radial (magnet added below)
    board=8.; disc=3+2*s; plate=2+3*s; out=(12 if lay=="A" else 7)*s+2
    wall+=3*s; board+=(15 if lay=='A' else 7)*s      # A: brings the model back to the drawn knee (gaps, screw heads, bearings)
    return wall,board,disc,plate,out
def gears(Rr,b,i,stage_T,n,Zs):
    """planetary stage: ring pitch radius Rr, face b (mm), ratio i, output torque (Nm) -> bending, contact MPa, module"""
    rs=Rr/(i-1); mod=2*rs/Zs; u=max((i-2)/2,.35); Ts=stage_T/i/.97
    F=Ts/(rs/1000)/n*1.25
    bend=F/(b*mod*(.484-2.87/Zs)); con=ZE*ZH*np.sqrt(F/(b*2*rs)*(u+1)/u)/np.sqrt(1.1)
    return bend,con,mod
BMAX,CMAX=500.,1500.      # peak limits, case-hardened steel (contact 1500 from memory; the knee unit runs 1470 at 300 Nm)
from functools import lru_cache
@lru_cache(None)
def cap_(Rr,b,i):
    n=4 if i<=5.3 else 3; top=0
    for Zs in (12,15,18,21):
        bn,cn,mod=gears(Rr,b,i,100.,n,Zs)
        if mod<.3:continue
        top=max(top,min(100*BMAX/bn,100*(CMAX/cn)**2))
    return top
def cap(Rr,b,i): return cap_(round(float(Rr),2),round(float(b),2),i)
def motor(Rg,L,hs,g=.5,hm=None):
    """Km (Nm/sqrt(W)) hot, copper mass, for a 36-slot 42-pole or scaled motor"""
    Rg_,L_=Rg/1e3,L/1e3; p=max(7,int(round(21*(Rg/49)**.5/7))*7); Ns={7:12,14:24,21:36}.get(p,36)
    hm=hm or 2.8*(Rg/49)**.5; k=p/(Rg+1.)
    B1=1.235*4/np.pi*np.sin(np.radians(.88*90))*np.sinh(k*hm)/np.sinh(k*(hm+g+.1))
    Ro=Rg-1.5-.5; Ri=Ro-hs; tp=2*np.pi*Rg/Ns; tw=max(.44*tp,1.0)
    A=max(0,np.pi*(Ro**2-Ri**2)-Ns*tw*hs)            # total slot area mm2
    Acu=.45*A; lt=L+.5*np.pi*(tp*.55)+2.                  # half-turn length mm
    # T = kw*B1*Rg*L * (total ampere conductors amplitude)/... : T/sqrt(P)
    Km=.785*.933*B1*Rg_*L_/np.sqrt(2)*np.sqrt(Acu*1e-6/(rho*lt*1e-3))
    return Km,Acu*lt*8.96e-6,p,Ri,.5*tp*.8+2,hm
def shear_cap(Rg,L,hs):  # torque where the iron saturates: 46 kPa is the knee unit at 300 Nm with 9.2 mm slots
    return 46e3*min(1,hs/9.2*(1 if hs<9.2 else 1))**.5*2*np.pi*(Rg/1e3)**2*L/1e3
def best(D,H,limb,tneed=None,vmin=8.,keep=False,nmax=60):
    top=None
    for lay in "AB":
        wall,board,disc,plate,out=pack(D,H,lay)
        for hs in np.arange(3,13,1.):
            hm=2.8*max(D/2-wall-2.5,8)**.5/7; Rg=D/2-wall-hm-.6
            if Rg<8:continue
            yoke=max(2.5,Rg*.075); Ri=Rg-2-hs-yoke
            if Ri<8:continue
            for L in np.arange(4,45,2.):
                Km,mcu,p,_,et,_=motor(Rg,L,hs)
                Tmcap=shear_cap(Rg,L,hs)
                Pc10=mcu*385*70/10                                # W that takes the winding 60 -> 130 C in 10 s
                Tm10=min(Km*np.sqrt(Pc10),Tmcap); Tm3=min(Km*np.sqrt(mcu*385*70/3),Tmcap)
                A=2*np.pi*(D/2e3)**2+np.pi*D*H*1e-6+limb; Pfe=12*(D*H*D/(122*92*122))
                # continuous: 25 + P/(A h) + .35*(scaled) P = 120
                rw=.35*(122*92)/(D*H); x=95/(1/(A*11)+rw)-Pfe*(1/(A*11))/(1/(A*11)+rw); Tmc=Km*np.sqrt(max(x,0))
                axial_in=L+2*et                                   # length usable inside the stator bore
                Rr1=Ri-3.5
                if lay=="A":
                    b2=H-(board+disc+plate+out+axial_in)
                    if b2<5:continue
                    Rr2=D/2-(9.5+10*(D/122))*(D/122)**.5; b2=min(b2,24.);b1=max(axial_in-8,5)*.7
                    opts=[(b1,b2,Rr1,Rr2)]
                else:
                    if board+disc+out+axial_in>H:continue
                    use=H-board-disc-out                          # bore length
                    opts=[(f*(use-4),(1-f)*(use-4),Rr1,Rr1) for f in(.3,.4)]+[(0,use-2,Rr1,Rr1)]
                for b1,b2,R1,R2 in opts:
                    for i2 in (4,4.95,6,7.5):
                        c2=cap(R2,min(b2,24),i2)
                        for i1 in ([1] if b1==0 else (3.5,4.67,6,7.5)):
                            Nn=i1*i2;ns=1 if b1==0 else 2
                            if Nn>nmax:continue
                            c=c2
                            if ns==2:c=min(c2,cap(R1,b1,i1)*i2*.97)
                            if c<=0:continue
                            e=ETA[ns]
                            t10=min(c,Tm10*Nn*e);t3=min(c,Tm3*Nn*e);tc=min(c/1.6,Tmc*Nn*e)
                            fel=p*Nn*vmin*1.25/2/np.pi
                            if fel>1600:continue                      # electrical frequency limit
                            sc=t3+t10 if tneed is None else min(t3/tneed[0],t10/tneed[1],tc/tneed[2])
                            if top is None or sc>top["sc"]*1.001:
                                top=dict(sc=sc,lay=lay,D=D,H=H,Rg=round(Rg,1),L=L,slot=hs,ratio=round(Nn,1),stages=ns,b1=round(b1,1),b2=round(min(b2,24),1),Rring=(round(R1,1),round(R2,1)),T3=round(t3),T10=round(t10),Tc=round(tc,1),gearcap=round(c),mass=round(2.69*D*D*H*np.pi/4e6*122**2*92/(122**2*92),2),fel=round(fel),limited="gear" if c<Tm10*Nn*e*1.02 else "motor")
    return top
