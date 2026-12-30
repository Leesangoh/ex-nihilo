"""Geometry of the four joint motors, and the figures that follow from it. Estimates only, nothing measured."""
import math as m
from size import mesh, ZE, ZH, rho
U={}
def unit(k,**a):
    a['k']=k; u=a; tp=2*m.pi*u['Rg']/u['Ns']; u['tp']=tp
    u['ec']=round(min(.5*tp*.75+1,4.4),1)
    u['Rm']=u['Rg']+.5+.1                    # magnet inner radius: 0.6 mm air gap to the core
    u['Rii']=round(u['Rm']+u['hm'],2); u['Rio']=round(u['Rii']+u['iron'],2)
    u['Rsb']=round(u['Rg']-u['tip']-u['hs'],2); u['Rsi']=round(u['Rsb']-u['yoke'],2)
    r=lambda x:round(x,2)
    u['zd0']=r(u['tf']+.8);u['zd1']=r(u['zd0']+u['td']);u['zc0']=r(u['zd1']+1.);u['zs0']=r(u['zc0']+u['ec']+.4)
    # board: 1.4 mm in front of the winding, 1.4 mm thick, power switches 1.0 mm, insulating sheet 0.5 mm
    nose=u['nose']=k!='f'                      # M, S and XS: output bearing in front of the board, so it can be larger
    front=.4+u['ec']+1.4+1.4+1.5+(u['fl']+u['bw'] if nose else u['tp_'])+u['tt']
    u['L']=r(u['H']-u['zs0']-front);u['zs1']=r(u['zs0']+u['L']);u['zc1']=r(u['zs1']+.4+u['ec'])
    u['zb0']=r(u['zc1']+1.4);u['zb1']=r(u['zb0']+1.4);u['zp0']=r(u['zb1']+1.5);u['zp1']=r(u['zp0']+(u['fl']+u['bw'] if nose else u['tp_']))
    # output bearing, encoder zone, ring gear
    u['zo0']=r(u['zp1']-u['bw']);u['ze0']=r(u['zb1']-1.2 if nose else u['zo0']-u['ez'])
    # gears: post bearing in the rotor hub, sun 1, planets 1, carrier 1, carrier 2 back plate, planets 2
    u['zh1']=r(u['zd0']+u['brh']+u['hf'])            # front of the hub
    u['zg0']=r(u['zh1']+.4);u['zg1']=r(u['zg0']+u['b1']);u['zk0']=r(u['zg1']+.4);u['zk1']=r(u['zk0']+u['tk'])
    u['zq0']=r(u['zk1']+.4);u['zq1']=r(u['zq0']+u['tq']);u['zw0']=r(u['zq1']+.4);u['zw1']=r(u['ze0']+u['ov']);u['b2']=r(u['zw1']-u['zw0'])
    s1,p1,n1=u['s1'];s2,p2,n2=u['s2'];u['i1']=1+u['zr']/s1;u['i2']=1+u['zr']/s2;u['N']=u['i1']*u['i2']
    assert (u['zr']-s1)==2*p1 and (u['zr']-s2)==2*p2 and (u['zr']+s1)%n1==0 and (u['zr']+s2)%n2==0
    for z,p,n in(u['s1'],u['s2']): assert m.sin(m.pi/n)*(z+p)>p+2.3,(k,z,p,n)
    U[k]=u;return u
def calc(u):
    Rg,L,hs=u['Rg'],u['L'],u['hs'];p=u['p'];k=p/(Rg+1.);hm=u['hm'];g=.6
    B1=1.3*.95*4/m.pi*m.sin(m.radians(.85*90))*m.sinh(k*hm)/m.sinh(k*(hm+g+.1));kw=.933
    phi=2/m.pi*B1*(m.pi*Rg/p)*L*1e-6
    Ns=u['Ns'];tw=u['tw'];Ri,Ro=u['Rsb'],Rg-u['tip'];As=m.pi*(Ro**2-Ri**2)/Ns-tw*(Ro-Ri)
    t,par=u['turns'],u['par'];Nph=Ns/3*t/par;lam=kw*Nph*phi;Kt=1.5*p*lam
    Acu=As*.45/(2*t)*1.0; lt=2*L+2*(tw+1.2+.55*(u['tp']-tw)/2*m.pi/2)+3     # one turn, mm
    R20=1.72e-8*(Ns/3/par*t*lt*1e-3)/(Acu*1e-6)/par;R=R20*(1+.0039*80)
    mcu=Ns*t*lt*Acu*8.96e-6;tau=46e3*min(1,hs/9.2)**.5;Tsat=tau*2*m.pi*(Rg/1e3)**2*L/1e3   # knee unit runs 46 kPa at 300 Nm
    def I(T): # 12 % loss of torque per amp at the saturation torque
        i=T/Kt
        for _ in range(60): i=T/(Kt*(1-.12*min(1.4,(i*Kt/Tsat))**2))
        return i
    eta=.97*.97
    def mot(To):return To/u['N']/eta
    heat=lambda To:1.5*I(mot(To))**2*R
    def solve(f,hi=2000):
        lo=0
        for _ in range(60):
            t_=(lo+hi)/2
            if f(t_):lo=t_
            else:hi=t_
        return lo
    s1,p1,n1=u['s1'];s2,p2,n2=u['s2'];md=u['m']
    def gear(To):
        T2=To/u['i2']/.97;T1=T2/u['i1']/.97
        return mesh(T1,s1,p1,md,u['b1'],n1),mesh(T2,s2,p2,md,u['b2'],n2)
    def gok(To,C=1500,B=500): (b1,c1),(b2,c2)=gear(To);return max(c1,c2)<C and max(b1,b2)<B
    Tg=solve(gok);Tm=Tsat*u['N']*eta
    T3=min(Tg,Tm,solve(lambda T:heat(T)*3<mcu*385*70));T10=min(Tg,Tm,solve(lambda T:heat(T)*10<mcu*385*70))
    D,H=u['D'],u['H'];rw=.35*(122*92)/(D*H);Pf=12*(D*H*D/(122*92*122));A=2*m.pi*(D/2e3)**2+m.pi*D*H*1e-6
    def cont(Ax):return min(solve(lambda T:25+(heat(T)+Pf)/((A+Ax)*11)+rw*heat(T)<120),Tg/1.6)
    def cont60(Ax):return min(solve(lambda T:25+(heat(T)+Pf)/((A+Ax)*11)<60),cont(Ax))   # case at most 60 C in 25 C air
    # standing still with one phase carrying the current peak: that phase takes 2/3 of the heat, twice the average
    still=lambda t,dT:min(Tg,Tm,solve(lambda T:heat(T)*2*t<mcu*385*dT))
    dmp=1.5*(p*lam)**2/R*u['N']**2;Tbr=1.5*p*lam**2/(2*Lq_)*u['N'] if (Lq_:=u['Lq']*1e-6) else 0
    Vm=48/m.sqrt(3)*.95;Lq=u['Lq']*1e-6
    def vmax(To):
        i=I(mot(To)) if To else 0
        return solve(lambda w:m.hypot(p*lam*w*u['N']+i*R,p*w*u['N']*Lq*i)<Vm,100)
    need=u['need'];i3=I(mot(T3))
    return dict(B1=round(B1,2),Kt=Kt,R20=R20,strand=Acu,mcu=mcu,Tsat_out=round(Tm),Tgear=round(Tg),T3=T3,T10=T10,Tc_limb=cont(u['limb']),Tc_bare=cont(0),Tc60_limb=cont60(u['limb']),Tc60_bare=cont60(0),still3=still(3,70),still10=still(10,70),damp=dmp,Tbrake=Tbr,limb=u['limb'],v0=vmax(0),vneed=vmax(need[0]),v3=vmax(T3),I3=i3,I10=I(mot(T10)),J3=i3/m.sqrt(2)/par/Acu,P3=heat(T3),
      gear_at_T3=[[round(x) for x in q] for q in gear(T3)],gear_at_need=[[round(x) for x in q] for q in gear(need[0])],ibus=(need[0]*8+heat(need[0]))/48,ibus3=(T3*min(8,vmax(T3))+heat(T3))/48,f8=p*u['N']*8/2/m.pi,rate=T3 and heat(T3)/(mcu*385),margin3=T3/need[0],margin10=T10/need[1],
      teeth20=[max(u['b1'],0),u['b2']])
# need = peak and hold from actuators_needed.json; S also turns the waist through a 1.3:1 belt
unit('f',ko='F',D=122.4,H=47,Rb=57.2,wall=1.9,Rg=49,hm=2.8,iron=1.8,hs=6.0,tip=1.4,yoke=2.1,tw=3.7,Ns=36,p=21,turns=6,par=2,Lq=32,tf=1.8,td=2.4,tp_=3.4,tt=2.2,
 bore=37.4,m=.8,zr=87,s1=(21,33,4),s2=(33,27,5),b1=5.8,tk=2.8,tq=3.,brh=5,hf=1.3,bi=30,bo=38,bw=8,ez=3.4,ov=-.4,need=(173,115.5),limb=.08)
unit('m',ko='M',D=84,H=64,fl=1.6,Rb=39.4,wall=1.5,Rg=33,hm=2.,iron=1.5,hs=4.8,tip=1.2,yoke=2.0,tw=3.9,Ns=24,p=14,turns=6,par=2,Lq=40,tf=1.6,td=1.8,tp_=3.6,tt=2.2,
 bore=23,m=.5,zr=83,s1=(17,33,4),s2=(25,29,4),b1=8,tk=2.5,tq=3,brh=5,hf=1.1,bi=25,bo=33,bw=8,ez=3.4,ov=-.4,need=(125,83.1),limb=.05)
unit('s',ko='S',D=66,H=58,fl=1.5,Rb=31,wall=1.4,Rg=25,hm=2.,iron=1.3,hs=4.6,tip=1.1,yoke=1.8,tw=2.9,Ns=24,p=14,turns=10,par=2,Lq=60,tf=1.5,td=1.6,tp_=3.2,tt=2.,
 bore=15.4,m=.5,zr=51,s1=(17,17,4),s2=(21,15,3),b1=7,tk=2,tq=3,brh=4,hf=1.0,bi=20,bo=25.5,bw=5,ez=3.2,ov=-.4,need=(39,25.9),limb=.03)
unit('x',ko='XS',D=48.6,H=54,fl=1.4,Rb=22,wall=1.2,Rg=16,hm=1.8,iron=1.7,hs=3.0,tip=.9,yoke=1.7,tw=3.8,Ns=12,p=7,turns=24,par=1,Lq=300,tf=1.4,td=1.4,tp_=3.,tt=1.8,
 bore=8.8,m=.25,zr=57,s1=(15,21,4),s2=(21,18,3),b1=6,tk=1.6,tq=3,brh=3,hf=.8,bi=10,bo=15.5,bw=5,ez=3.,ov=-5,need=(8.7,5.8),limb=.02)
# output bearing: size, static rating C0 in N, source. M0 = C0 x pitch diameter / 2 (IKO formula with no other load)
BRG={'f':('60 x 76 x 8 CRBS608V, full complement of rollers',11700,'IKO catalogue'),'m':('50 x 66 x 8 CRBS508V, full complement of rollers',9800,'IKO catalogue'),
 's':('40 x 51 x 5 CRBT405A',2520,'IKO catalogue'),'x':('20 x 31 x 5 CRBT205A',1290,'IKO catalogue')}
def tilt(k):
    u=U[k];M0=BRG[k][1]*(u['bi']+u['bo'])/2e3;return M0,M0/1.5
if __name__=='__main__':
    for k,u in U.items():
        c=calc(u);print(k,{q:u[q] for q in('Rii','Rio','Rsb','Rsi','L','b2','zs0','zs1','zb0','zp0','zp1','zo0','ze0','zg0','zk0','zq0','zw0','zw1','ec')},'N',round(u['N'],2))
        print('   ',{a:(round(b,4) if isinstance(b,float) else b) for a,b in c.items()})
