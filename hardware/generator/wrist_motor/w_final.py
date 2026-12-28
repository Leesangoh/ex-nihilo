"""final numbers of size W and of the wrist drive. python3 w_final.py -> w.json . Calculated, nothing measured."""
from calc import *; from kin import *; import math,json
L=24.;F=870.; u=unit(L); p=5
AR=13.; ANG=5.; A_,H_=AR*math.cos(math.radians(ANG)),AR*math.sin(math.radians(ANG)); LR=74.9; K=W(c=12.7,b=8.3,a=A_,h=H_,L=LR)
# winding: turns per tooth chosen so that 8 rad/s pitch at peak force fits 48 V
Ri,tw,Acu=u['Ri']/1e3,u['tw'],u['Acu']; tau=math.pi*Ri/p; phi=u['B1']*2/math.pi*tau*L/1e3
def elec(nt):
    N=4*nt; lam=.933*N*phi; Kt=1.5*p*lam; Rc=lambda T:rho(T)*(2*N*u['lt']/1e3)/((Acu/12)/(2*nt)*1e-6)      # two coil sides per slot
    Lph=N*nt*4e-7*math.pi*(L/1e3)*2*(2.6/(3*4.)+.55+.5)*1.3; Vm=48/3**.5*.95
    def wmax(Ts,T=100):
        iq=Ts/Kt; w=0
        for w_ in np.arange(0,3000,2.):
            we=p*w_; Vq=we*lam+Rc(T)*iq; Vd=we*Lph*iq
            if math.hypot(Vq,Vd)>Vm: break
            w=w_
        return w
    return dict(turns_per_tooth=nt,Kt=Kt,R20=Rc(20),R100=Rc(100),Lph=Lph,wmax=wmax,wire_d=math.sqrt((Acu/12)/(2*nt)*4/math.pi))
e=None
for nt in range(10,40):
    x=elec(nt); w=x['wmax'](F/u['F_per_Nm'])
    if w<760: break
    e=x
Tpk=F/u['F_per_Nm']; mm=LEAD/2/math.pi; v=lambda w:w*mm      # mm/s
w0,wp=e['wmax'](0),e['wmax'](Tpk)
s=[K.pose(q,d)[2][:,2] for q,d in G]; z0=K.pose(0,0)[2][0,2]; st=(min(map(min,s))-z0,max(map(max,s))-z0)
jp=max(abs(K.jac(q,0)[:,0]).max() for q in range(-60,61,5)); js=max(abs(K.jac(q,d)[:,1]).max() for q,d in G)
def T(FF,ax,q,d): t=[0,0]; t[ax]=1; return round(float(FF/abs(K.force(q,d,t)).max()),1)
def table(FF): return {'pitch_at':{str(q):T(FF,0,q,0) for q in(-60,-45,-30,0,30,45,60)},'side_at_pitch_0':{str(d):T(FF,1,0,d) for d in(0,10,20,35)},'side_at_pitch':{str(q):T(FF,1,q,0) for q in(-60,-45,-30,30,45,60)}}
F3=min(F,u['F3']);F10=min(F,u['F10']);Fc=u['Fc']
R0=[abs(K.jac(0,0)[0,j])*2*math.pi/(LEAD/1e3) for j in(0,1)]; Jm=json.load(open('WORK/wmotor/J.json'))
# screw 6 x 1, ball 0.8, one circuit of 3.5 turns; static load: Hertz limit 4000 MPa from ISO 3408 form  C0a = k0 z i sin(a) D^2 with k0 from f_rs=.54
Dw,Dpw,turns,al=.8,6.2,3.5,45; z=math.floor(math.pi*Dpw/(math.cos(math.atan(1/(math.pi*Dpw)))*Dw)-1)
sig=4000;Ek=2.059e5/(1-.3**2)
def hertz(FF,fr=.54):  # peak contact pressure on the screw side: load per ball, curvatures in 1/mm
    Q=FF/(z*turns*math.sin(math.radians(al)))*1.2; g=Dw*math.cos(math.radians(al))/Dpw
    r11,r12,r21,r22=2/Dw,2/Dw,-1/(fr*Dw),2/Dw*g/(1-g); S=r11+r12+r21+r22; Fd=(r11-r12+0*1+abs(r21-r22))/S
    from scipy.optimize import brentq; from scipy.special import ellipk,ellipe
    f=lambda k:((k*k+1)*ellipe(1-1/k/k)-2*ellipk(1-1/k/k))/((k*k-1)*ellipe(1-1/k/k))-Fd
    k=brentq(f,1.0001,60);E_=ellipe(1-1/k/k); a=(6*k*k*E_*Q/(math.pi*S*Ek))**(1/3); return 1.5*Q/(math.pi*a*a/k),Q
h,Q=hertz(F); C0=F*(sig/h)**3
bearing='pair 71801, 12 x 21 x 5'
out=dict(size='W',F_peak_N=F,F3_N=round(u['F3']),F10_N=round(F10),F_cont_N=round(Fc),Km=u['Km'],Tpk=Tpk,Tc=u['Tc'],B1=u['B1'],J=Jm,rpm0=w0*30/math.pi,rpm_pk=wp*30/math.pi,mm_s=(v(w0),v(wp)),joint_speed=dict(pitch_noload=v(w0)/1e3/jp,pitch_peak=v(wp)/1e3/jp,side_noload=v(w0)/1e3/js,side_peak=v(wp)/1e3/js,pitch_mid=v(wp)/1e3/abs(K.jac(0,0)[0,0]),side_mid=v(wp)/1e3/abs(K.jac(0,0)[0,1])),elec={k:x for k,x in e.items() if k!='wmax'},I_peak=Tpk/e['Kt'],I_cont=u['Tc']/e['Kt'],loss_peak_W=(Tpk/u['Km'])**2,fe_Hz=p*wp/2/math.pi,stroke=st,pivot0=z0,LR=LR,peak=table(F3),ten=table(F10),cont=table(Fc),ratio=R0,refl=[Jm*2*r*r for r in R0],screw=dict(C0_N=C0,hertz_MPa=h,z=z,core_MPa=F/(math.pi/4*5.2**2)),tooth_T=1.55,yoke_T=u['By'],mcu_g=u['mcu']*1e3,shear_kPa=Tpk/(2*math.pi*(Ri)**2*L/1e3)/1e3,temp_rise_3s=(Tpk/u['Km'])**2*3/(u['mcu']*385),temp_rise_10s=(Tpk/u['Km'])**2*10/(u['mcu']*385))
if __name__=='__main__':
    json.dump(out,open('w.json','w'),indent=1,default=float); print(json.dumps(out,indent=0,default=float))
