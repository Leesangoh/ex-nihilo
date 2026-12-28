"""Sizing estimate for the L actuator, 300 Nm knee and hip joint. Nothing here is measured.

Sizes match the drawn parts. Run: python3 actuator_L_calc.py [out.json]
Units: SI unless a name says mm. Assumptions are marked with (A)."""
import math as m, json, sys
MASS=2.80   # kg, from the drawn parts and their densities
# ---- gears
Z1s,Z1p,Z1r,m1,n1,b1=18,24,66,.8,3,11
Z2s,Z2p,Z2r,m2,n2,b2=21,31,83,1.0,4,14
i1=1+Z1r/Z1s;i2=1+Z2r/Z2s;N=i1*i2;eta=.97*.97 # (A) 97 % per stage
def Yl(z): return .484-2.87/z      # Lewis form factor, 20 deg full depth
ZE,ZH=189.8,2.49
def mesh(T,zs,zp,mod,b,n,Kg=1.25):
    F=T/(zs*mod/2/1000)/n*Kg; u=zp/zs
    bs=F/(b*mod*Yl(zs)); H=ZE*ZH*m.sqrt(F/(b*zs*mod)*(u+1)/u)/m.sqrt(1.1)
    return F,bs,H
print('ratio',round(i1,3),round(i2,3),round(N,2))
def loads(To):
    Ts2=To/i2/.97; Ts1=Ts2/i1/.97
    return Ts1,Ts2
for To in(300,90):
    T1,T2=loads(To); 
    print('To',To,'Tmotor',round(T1,2),'Tsun2',round(T2,1))
    for nme,a in(('st1',mesh(T1,Z1s,Z1p,m1,b1,n1)),('st2',mesh(T2,Z2s,Z2p,m2,b2,n2))): print('  ',nme,'F %.0f N bending %.0f MPa contact %.0f MPa'%a)
    F=T2/(Z2s*m2/2000)/n2*1.25; Fp=2*F; d=10
    print('   planet pin load %.0f N, shear in d%d both ends %.0f MPa, needle bearing p=%.0f MPa'%(Fp,d,Fp/2/(m.pi/4*d*d),Fp/(d*14)))
    print('   carrier: 4 pins at r 26 mm each %.0f N'%(To/.026/4))
# ---- motor
Ns,p=36,21; Rg=.049; L=.020; g=.6;hm=2.8;Br=1.3*.95; k=p/50.   # N42SH, warm (A)
B1=Br*4/m.pi*m.sin(m.radians(.88*90))*m.sinh(k*hm)/m.sinh(k*(hm+g+.1)); kw=.933
phi=2/m.pi*B1*(m.pi*Rg/p)*L
turns=6; par=2; Nph=Ns/3*turns/par; lam=kw*Nph*phi; Kt=1.5*p*lam
tw=3.8; Ri,Ro=37.8,47.0; Aslot=sum((2*m.pi*r/Ns-tw) for r in [Ri+(Ro-Ri)*(j+.5)/50 for j in range(50)])*(Ro-Ri)/50
fill=.45; Acu=Aslot*fill/(2*turns); lt=2*(L*1000)+2*8.5+8   # fill (A): orthocyclic or flat wire
R20=1.72e-8*(Ns/3/par*turns*lt/1000)/(Acu*1e-6)/par; R=R20*(1+.0039*80)
mcu=Ns*turns*lt*Acu*8.96e-6
print('B1 %.2f T  Kt %.4f Nm/A(amplitude)  slot %.1f mm2 strand %.2f mm2 R20 %.1f mOhm Rhot %.1f copper %.3f kg'%(B1,Kt,Aslot,Acu,R20*1e3,R*1e3,mcu))
def I_for(T): # saturation knee guess: 12% loss at 14 Nm
    I=T/Kt
    for _ in range(50): I=T/(Kt*(1-.12*(I/140)**2 if I<250 else .5))
    return I
Lq=0.5*28e-6
for To in(300,90):
    T1=loads(To)[0]; I=I_for(T1); J=I/par/m.sqrt(2)/Acu; Pcu=1.5*I*I*R
    print('To',To,'I amp %.0f A, J %.1f A/mm2 rms, copper loss %.0f W'%(I,J,Pcu))
# speed limit
Vm=48/m.sqrt(3)*.95
def vmax(To):
    T1=loads(To)[0]; I=I_for(T1) if To else 0
    lo,hi=0,60
    for _ in range(60):
        w=(lo+hi)/2; wm=w*N; e=p*lam*wm+I*R; x=p*wm*Lq*I
        if m.hypot(e,x)<Vm: lo=w
        else: hi=w
    return lo
for To in(0,90,200,300): print('speed at',To,'Nm = %.1f rad/s'%vmax(To))
# ---- heat, continuous
P90=1.5*I_for(loads(90)[0])**2*R
for Pfe,A,h,lab in((12,.036,12,'bare in still air'),(12,.036+.10,11,'bolted to aluminium limb, 0.10 m2 extra')):
    dT=(P90+Pfe)/(A*h); dw=(P90+Pfe)*.35; print(lab,'case +%.0f C, winding %.0f C in 25 C air'%(dT,25+dT+dw))
    lo,hi=0,200
    for _ in range(50):
        T=(lo+hi)/2; P=1.5*I_for(loads(T)[0])**2*R+Pfe
        if 25+P/(A*h)+.35*P<120: lo=T
        else: hi=T
    print('   continuous torque for 120 C winding: %.0f Nm'%lo)
Pk=1.5*I_for(loads(300)[0])**2*R; print('300 Nm: winding heats %.1f C/s, seconds from 60 to 130 C: %.0f'%(Pk/(mcu*385),70/(Pk/(mcu*385))))
# rotor inertia, from the drawn masses
def ri_(M,ro,ri): return M*(ro**2+ri**2)/2
J=ri_(.1223,.0524,.0496)+ri_(.1181,.0542,.0524)+ri_(.0326,.0542,.012)+ri_(.0503,.0130,.005)
J+=3*(.0176+.002)*.0168**2/i1**2+ri_(.1132,.021,.008)/i1**2   # stage 1 carrier and planets, small
print('rotor side inertia %.2e reflected %.3f kgm2'%(J,J*N*N))
def cont(A,h):
    lo,hi=0,250
    for _ in range(50):
        T=(lo+hi)/2; P=1.5*I_for(loads(T)[0])**2*R+12
        if 25+P/(A*h)+.35*P<120: lo=T
        else: hi=T
    return lo
# highest torque that still reaches 14 rad/s
lo,hi=0,300
for _ in range(50):
    T=(lo+hi)/2
    if vmax(T)>14: lo=T
    else: hi=T
rate=Pk/(mcu*385)
# ---- battery side, terminals and fuse
def bus(To,w): P=1.5*I_for(loads(To)[0])**2*R; return (To*w/eta+P+12)/48
Ib90,Ib300=bus(90,14),bus(300,vmax(300))
print('battery current: %.0f A at 90 Nm and 14 rad/s, %.0f A at 300 Nm and %.1f rad/s'%(Ib90,Ib300,vmax(300)))
# phase leads, 2.5 mm2 copper: adiabatic rise during a full 6 s peak
Irms=I_for(loads(300)[0])/m.sqrt(2); print('phase lead %.0f A rms, 6 s rise %.0f C'%(Irms,2.1e-8*Irms**2*6/(385*8960*(2.5e-6)**2)))
# ---- things that lock the gear rings, by hand
Tr2=300*Z2r/(Z2r+Z2s); Tr1=loads(300)[1]*Z1r/(Z1r+Z1s)
for nme,T,rad,n,d,Lp in(('ring 2',Tr2,47.5,6,3,15.2),('ring 1',Tr1,31,4,2.5,12)):
    Fp=T/rad*1000/n*1.25; print('%s: reaction %.0f Nm, %.0f N per pin, bearing %.0f MPa, pin shear %.0f MPa'%(nme,T,Fp,Fp/(d/2*Lp),Fp/(d*Lp)))
# rotor joint: 14 Nm on 6 M2.5 screws (shear only, no friction) and on the 3 keys if the glue fails
Tm=loads(300)[0]; print('rotor: %.0f N per M2.5 screw = %.0f MPa shear; key %.0f N, %.0f MPa; glue %.2f MPa'%(Tm/.01175/6,Tm/.01175/6/3.39,Tm/.0533/3,Tm/.0533/3/(1.8*1.0),Tm/.0524/(2*m.pi*52.4*3)))
Fs=300/.0427/2; print('end stop: %.0f N on each of 2, bearing %.0f MPa, lug root shear %.0f MPa'%(Fs,Fs/(4.4*4.9),Fs/(4.4*9.6)))
# torque with a 120 A drive (closest off-the-shelf board)
lo2,hi2=0,300
for _ in range(50):
    T=(lo2+hi2)/2
    if I_for(loads(T)[0])<120: lo2=T
    else: hi2=T
print('torque at 120 A: %.0f Nm'%lo2)
out={"name":"L","joint_use":["knee","hip"],"all_figures_are":"calculated estimates, nothing measured",
"peak_torque_Nm":{"value":300,"basis":"estimate: motor current and gear stress","limit_s_from_60C":round(70/rate,1),"note":"winding heats about %.0f C/s at 300 Nm"%rate},
"continuous_torque_Nm":{"value":90,"basis":"estimate: lumped heat model, winding at most 120 C in 25 C air","condition":"only when bolted to an aluminium limb that adds about 0.10 m2 of surface","limit_with_that_limb_Nm":round(cont(.136,11)),"limit_alone_in_still_air_Nm":round(cont(.036,12))},
"max_speed_rad_s":{"no_load":round(vmax(0),1),"at_90_Nm":round(vmax(90),1),"at_200_Nm":round(vmax(200),1),"at_300_Nm":round(vmax(300),1),"basis":"estimate at 48 V, no field weakening","torque_up_to_which_14_rad_s_holds_Nm":round(lo)},
"torque_speed_curve":[[t,round(vmax(t),2)] for t in(0,50,100,150,200,250,300)],
"mass_kg":{"value":MASS,"basis":"from drawn volumes and catalogue densities, without wiring, grease and connectors"},
"reduction":{"value":round(N,4),"basis":"exact, from tooth counts 18/24/66 and 21/31/83"},
"reflected_inertia_kgm2":{"value":round(J*N*N,3),"basis":"estimate from drawn masses"},
"rotor_inertia_kgm2":round(J,7),"gearbox_efficiency":{"value":round(eta,3),"basis":"assumed"},
"friction_torque_Nm":{"coulomb":1.5,"basis":"guess, tune on a real unit"},
"Kt_Nm_per_A_amplitude":round(Kt,4),"phase_resistance_ohm_20C":round(R20,4),"pole_pairs":p,"bus_V":48,
"current_A_amplitude":{"at_300_Nm":round(I_for(loads(300)[0])),"at_90_Nm":round(I_for(loads(90)[0]))},
"battery_current_A":{"at_90_Nm_14_rad_s":round(Ib90),"at_300_Nm_top_speed":round(Ib300),"basis":"estimate at 48 V"},
"torque_with_120_A_drive_Nm":round(lo2),
"protection":{"winding_derate_C":110,"winding_trip_C":130,"basis":"PT1000 for the controller, separate PTC trip in hardware","fuse":"60 A at the battery","bus_clamp_V":58},
"hard_stop_rad":[-2.496,0.052],"hard_stop_static_Nm":300,"hard_stop_note":"not checked for impact; slow down before the stop",
"outer_size_mm":{"over_lugs":140,"body":117,"over_bosses":124,"terminal_block_radius":72,"length":92},
"copper_loss_W":{"at_300_Nm":round(Pk),"at_90_Nm":round(P90)},
"range_of_motion_rad":[-2.443,0.0],"backdrivable":True,"holds_when_power_is_off":False,
"targets":{"peak 300 Nm":"met by calculation","continuous 90 Nm":"met only with the limb as heat sink","14 rad/s":"met up to about %d Nm, not at full torque"%round(lo),"2.5 kg":"missed" if MASS>2.5 else "met","300 dollars":"not verified, no quotes"}}
print(json.dumps(out,ensure_ascii=False,indent=1))
if len(sys.argv)>1: json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
