"""The two hand motors. All values are estimates, nothing was measured.
Inner rotor motor (12 slots, 10 poles) + two planet stages (sun 9, planet 30, ring 69, 8.667:1 each).
Run: python3 hand_motors_calc.py  -> hand_motors_calc.json"""
import json, math
from math import pi, sqrt
MU0=4e-7*pi; RHO20=1.72e-8; ALPHA=0.0039
S,P,R=9,30,69; i1=1+R/S; RATIO=i1*i1
MOTORS={
 # Lengths in mm. r_g inner radius of the stator, mag magnet thickness, r_yi slot bottom, r_o outside of the stator
 'finger':dict(OD=16,stack=4.3,r_o=7.5,r_yi=6.75,r_si=4.75,r_g=4.2,mag=1.25,gap=0.25,tooth=1.0,m=0.2,b1=1.0,b2=3.35,pin=2.0,
     body_g=9.0,area_cm2=9.0,lever_mm=51,V=18,turns=33),
 'palm':dict(OD=20,stack=7.0,r_o=9.4,r_yi=8.45,r_si=5.95,r_g=5.25,mag=1.6,gap=0.30,tooth=1.25,m=0.25,b1=1.5,b2=5.4,pin=2.8,
     body_g=20.0,area_cm2=17.5,lever_mm=95,V=18,turns=20),
}
def motor(d,fill=0.38,Br=1.38,kw=0.933,Tw=100.):
    r=d['r_g']/1e3; L=d['stack']/1e3; g=d['gap']/1e3; hm=d['mag']/1e3
    # Mean flux density: Br 6% lower at a magnet temperature of 80 degrees, leakage 8%, end effect 6% (short core)
    Bg=0.92*0.94*(Br*0.94)*hm/(hm+1.05*g*1.12); B1=Bg*4/pi*math.sin(math.radians(0.87*90))
    # Copper area: slot area x fill factor
    slot=pi*(d['r_yi']**2-d['r_si']**2)-12*d['tooth']*(d['r_yi']-d['r_si']); Acu=slot*fill*1e-6
    coil_w=(2*pi*(d['r_yi']+d['r_si'])/2/12)/1e3
    lt=L+1.35*coil_w            # Length of one turn with its end winding
    rho=RHO20*(1+ALPHA*(Tw-20))
    B1*=0.87                    # Share lost to small magnets and assembly errors, assumed
    Km=kw*B1*r*L/sqrt(2)*sqrt(Acu/(rho*lt))
    # Flux density in the tooth (air gap flux only)
    Bt=Bg*0.87*(2*pi*d['r_g']/12)/d['tooth']*0.95
    N=d['turns']*4                # Equivalent turns in series (4 coils)
    Kt=1.5*kw*B1*2*N*r*L          # Nm per A (amplitude)
    a_c=Acu/(3*2*N); Rph=rho*2*N*lt/a_c
    cu_g=Acu*lt*8960*1e3; fe_g=(pi*(d['r_o']**2-d['r_g']**2)-slot-pi*(d['r_si']**2-d['r_g']**2)*0.3)*d['stack']*7.6e-3
    ro=(d['r_g']-d['gap']); Lr=d['stack']+0.6
    J=0.5*pi*(ro/1e3)**4*Lr/1e3*7600
    return dict(B_gap=Bg,Km=Km,Kt=Kt,Rph=Rph,Acu_mm2=Acu*1e6,wire_d=sqrt(4*a_c/pi)*1e3,cu_g=cu_g,fe_g=fe_g,Bt=Bt,J=J,lt=lt*1e3)
def eff(T,Tfr): return 0.93*T/(T+Tfr)          # Two gear stages 0.965^2, assumed
def thermal(d,q,Pw,t,T0=40,Tamb=30,h=14,link=0.0,Tstart=None):
    """Thermal model with three points: winding, core, body. link W/K is the heat that leaves through the structure of the finger."""
    Cw=q['cu_g']*0.385+0.3; Cs=q['fe_g']*0.46; Cb=d['body_g']*0.5
    Aw=2*12*(d['r_yi']-d['r_si'])*d['stack']*1e-6+2*pi*d['r_yi']*d['stack']*1e-6*0.6
    Gws=Aw/(0.15e-3/0.2+0.12e-3/0.6); Gsb=2*pi*d['r_o']*d['stack']*1e-6/(0.03e-3/0.8)*0.6
    Gba=h*d['area_cm2']*1e-4+link
    Tw=Ts=Tb=T0; dt=0.002; n=int(t/dt); rec=[]
    for k in range(n):
        pcu=Pw*(1+ALPHA*(Tw-100))/(1); 
        qa=Gws*(Tw-Ts); qb=Gsb*(Ts-Tb); qc=Gba*(Tb-Tamb)
        Tw+=dt*(pcu-qa)/Cw; Ts+=dt*(qa-qb)/Cs; Tb+=dt*(qb-qc)/Cb
    return Tw,Ts,Tb,Gws,Gba
SUN=json.load(open((__file__ if '__file__' in globals() else './x').rsplit('/',1)[0]+'/sun_gear_true_profile.json'))['chosen']
def gear_stage(T_in,m,b,share=1.2,KA=1.15,E=207e3,nu=0.3,x=0.42,hap=0.9):
    """Between the sun and one planet. Tooth root with the true hobbed shape (YF*YS), surface pressure at the worst point, where one pair carries all."""
    A=math.radians(20); F=T_in*1e3/(S*m/2)/3*share*KA; Fn=F/math.cos(A)
    ra=S/2+x+1; rb=S/2*math.cos(A); r1=sqrt(ra*ra-rb*rb)-pi*math.cos(A); r2=(S+P)/2*math.sin(A)-r1
    sH=sqrt(Fn/(pi*b)*(1/(r1*m)+1/(r2*m))/(2*(1-nu**2)/E))
    rp=P/2*math.sin(A); rr=R/2*math.sin(A); sHr=sqrt(Fn/(pi*b)*(1/(rp*m)-1/(rr*m))/((1-nu**2)*(1/207e3+1/114e3)))
    return dict(F=F,bend_sun=F/(b*m)*SUN['YFYS'],bend_planet=F/(b*m)*SUN['planet_YFYS'],hertz=sH,hertz_ring_ti=sHr)
SH_LIM=1500.; MARGIN=1.1             # Carbonitrided steel, ISO 6336-5 grade MQ. Margin 1.1
def life_torque(T,sH,cycles):
    """One bend and stretch touches a sun tooth 13.4 times (105 degrees and back, 3 planets)"""
    n=cycles*2*105/360*(i1-1)*3; ZN=min(1.6,max(1.0,(5e7/n)**(math.log(1.6)/math.log(5e7/1e5))))
    return T*(SH_LIM*ZN/MARGIN/sH)**2
out={'ratio':RATIO,'stage':i1}
for n,d in MOTORS.items():
    q=motor(d); r={k:round(v,5) if abs(v)<1 else round(v,3) for k,v in q.items()}
    Tfr={'finger':0.018,'palm':0.030}[n]   # No load friction when driven backwards (output shaft), estimated
    # 10 seconds: start at 40 degrees, winding up to 115, inside the saturation limit of the iron
    def tq(Pw): Tm=q['Km']*sqrt(Pw); T=Tm*RATIO; return T*eff(T,Tfr),Tm
    def maxP(t,Tlim,Tb_lim=None,T0=40,link=0.0):
        lo,hi=0.05,200
        for _ in range(26):
            mid=(lo+hi)/2; a=thermal(d,q,mid,t,T0=T0,link=link); ok=a[0]<Tlim and (Tb_lim is None or a[2]<Tb_lim)
            lo,hi=(mid,hi) if ok else (lo,mid)
        return lo
    P10=maxP(10,115,Tb_lim=60); P1=min(maxP(1.0,115),60)
    # Continuous: surface at 48 degrees (safe to touch in the standard), 30 around, heat into the hand structure separately
    G0=thermal(d,q,0.1,0.01)[4]; Pc=G0*(48-30); Gl={'finger':0.02,'palm':0.05}[n]; Pcl=(G0+Gl)*(48-30)
    r['cont']=dict(P_alone=round(Pc,2),T_alone=round(tq(Pc)[0],3),P_in_hand=round(Pcl,2),T_in_hand=round(tq(Pcl)[0],3),link_W_per_K=Gl)
    r['s10']=dict(P=round(P10,1),T=round(tq(P10)[0],3)); r['s1']=dict(P=round(P1,1),T=round(tq(P1)[0],3))
    for name,T in (('finger',0.77),('palm',1.43)):
        if name==n:
            Tm=T/0.93/RATIO*(1+Tfr/T); Pn=(Tm/q['Km'])**2; a=thermal(d,q,Pn,10); r['target']=dict(T=T,motor_mNm=round(Tm*1e3,2),P=round(Pn,1),T_wind_10s=round(a[0]),T_body_10s=round(a[2]),A_peak=round(Tm/q['Kt'],2))
    # Speed: 18 V, SVPWM modulation 0.9
    Ke=q['Kt']/1.5
    def speed(T): I=T/0.93/RATIO/q['Kt']; return (0.9*d['V']/sqrt(3)-I*q['Rph'])/Ke/RATIO
    r['speed']={str(T):round(speed(T),1) for T in (0,0.4,0.77,1.0,1.43)}
    r['J_reflected']=q['J']*RATIO**2; r['pushback_Nm']=Tfr; r['tip_mass_g']=round(r['J_reflected']/(d['lever_mm']/1e3)**2*1e3,1); r['pushback_tip_N']=round(Tfr/(d['lever_mm']/1e3),2)
    Tp={'finger':1.1,'palm':2.2}[n]; Td=r['target']['T']
    r['gears']={}
    for lab,T in (('target',Td),('peak',Tp)):
        T2=T/i1/0.965; T1=T2/i1/0.965
        r['gears'][lab]=dict(stage1=gear_stage(T1,d['m'],d['b1']),stage2=gear_stage(T2,d['m'],d['b2']),
           sun2_torsion=16*T2*1e3/(pi*(2*SUN['root_radius_m']*d['m'])**3),
           pin_bend=2*T*1e3/((S+P)*d['m']/2)/3*1.2*(d['b2']/2+0.15)/(pi*d['pin']**3/32))
    g2=r['gears']['target']['stage2']['hertz']
    r['life_Nm']={'1e6_cycles':round(life_torque(Td,g2,1e6),2),'1e5_cycles':round(life_torque(Td,g2,1e5),2),'1e4_cycles':round(life_torque(Td,g2,1e4),2)}
    # What sets the continuous torque: one change at a time
    base=tq(Pcl)[0]; rows={}
    rows['body temperature limit 48 -> 60 degrees']=tq((G0+Gl)*30)[0]
    rows['heat leaves through the whole finger shell (3 times the path)']=tq((G0+3*Gl)*18)[0]
    rows['copper fill 0.38 -> 0.50']=tq(Pcl*0.50/0.38)[0]
    rows['gear ratio 75 -> 100']=base*100/RATIO
    rows['core 1 mm longer']=tq(Pcl)[0]*(d['stack']+1)/d['stack']*sqrt(q['lt']/(q['lt']+1))
    r['continuous_sensitivity_Nm']={k:round(v,2) for k,v in rows.items()}; r['continuous_sensitivity_Nm']['now']=round(base,2)
    out[n]=r
print(json.dumps(out,indent=1,ensure_ascii=False,default=lambda v:round(v,4)))
json.dump(out,open(__file__.replace('.py','.json') if '__file__' in globals() else 'hand_motors_calc.json','w'),indent=1,ensure_ascii=False)
