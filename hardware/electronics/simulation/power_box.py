"""Checks of the power box and of the drive's bus with ngspice and a loop calculation. Prints what is asserted in the design."""
import numpy as np,subprocess,re
def spice(net,meas):
    open('/tmp/a.cir','w').write('* t\n'+net+'\n.end\n'); o=subprocess.run(['ngspice','-b','/tmp/a.cir'],capture_output=True,text=True); s=o.stdout+o.stderr; r={}
    for m in meas: 
        q=re.search(rf'^{m}\s*=\s*([-\d.e+]+)',s,re.M); r[m]=float(q[1]) if q else None
    return r
# 1 pre-charge: four 220 ohm in parallel into every capacitor on the 48 V bus
C=(2*24*4.7+3*20*2.2+11*16*2.2+7*12*2.2+7*5*2.2+10*4.7)*1e-6+3*470e-6
r=spice(f'''V1 a 0 54.6
R1 a b 55
C1 b 0 {C} ic=0
.tran 1m 2 uic
.meas tran t95 when v(b)=51.87
.meas tran v1 find v(b) at=1
.meas tran e integ par('(v(a)-v(b))*(v(a)-v(b))/55') from=0 to=2''',['t95','v1','e'])
print(f'pre-charge: bus {C*1e6:.0f} uF, 95 % after {r["t95"]:.2f} s, heat {r["e"]:.1f} J in four resistors, first current {54.6/55:.2f} A')
# 2 brake resistor: 1 kW comes back into a bus without battery
r=spice('''I1 0 b 18
C1 b 0 2.4m ic=50
R1 b p 215k
R2 p 0 10k
Rf p o 820k
Rp o v5 4.7k
V5 v5 0 5
Vr ref 0 2.5
S1 o 0 ref p sw
S2 rb 0 o 0 sm
Rb b rb 3
.model sw sw vt=0 vh=1m ron=50 roff=100meg
.model sm sw vt=2.5 vh=.1 ron=2m roff=100meg
.tran 2u 40m uic
.meas tran vmax max v(b) from=5m to=40m
.meas tran vmin min v(b) from=5m to=40m''',['vmax','vmin'])
print(f'brake resistor at about 1 kW of returned power: bus between {r["vmin"]:.1f} and {r["vmax"]:.1f} V')
# 3 stop timers: button opens at 0.1 s
for n,RC,vt,le in(('A, comparator 2.5 V',(205e3,22e-6),2.5,0.),('B, Schmitt gate',(51e3,47e-6),1.7,0.),('B, worst leakage 5 uA out',(51e3,47e-6),1.7,5e-6),('A, C -20 %, R -1 %',(203e3,17.6e-6),2.5,0),('B, C +20 %, gate threshold 1.2 V',(51.5e3,56.4e-6),1.2,0)):
    r=spice(f'''V1 a 0 pulse(5 0 .1 1u 1u 100 200)
R0 a 0 10k
D1 a k d
.model d d(is=2e-7 n=1.03)
R1 k c 100
C1 c 0 {RC[1]} ic=4.7
R2 c 0 {RC[0]}
I1 c 0 {le}
.tran 2m 9 uic
.meas tran t when v(c)={vt} fall=1''',['t']); print(f'stop channel {n}: off {r["t"]-.1:.2f} s after the button')
# 4 loops of the 24 V and 18 V supplies (LM5146, voltage mode, modulator gain 15)
f=np.logspace(2,5.4,4000); s=2j*np.pi*f
for v,L,Cn,Io in((24,10e-6,5*8e-6,10),(24,10e-6,5*8e-6,.5),(18,8.2e-6,5*11e-6,10),(24,10e-6,5*12e-6,10)):
    R=v/Io; Zc=1/(s*Cn)+1e-3; Zo=1/(1/R+1/Zc); G=15*Zo/(Zo+s*L+15e-3); Z1=1/(1/20e3+1/(1050+1/(s*1e-9))); Z2=1/(s*180e-12+1/(5900+1/(s*6.8e-9))); T=G*Z2/Z1; k=np.where((abs(T[:-1])>1)&(abs(T[1:])<=1))[0][-1]; ph=np.degrees(np.unwrap(np.angle(T)))
    print(f'{v} V supply, {Io} A, {Cn*1e6:.0f} uF: crossover {f[k]/1e3:.0f} kHz, phase margin {180+ph[k]-360*round((180+ph[k])/360):.0f} deg')
# 5 ripple on the bus of a drive at its largest current: space vector PWM, 100 kHz, ceramic capacitors at about 40 % of their value at 50 V
def ripple(I,C,fs=1e5,V=50,m=.5,Lw=.6e-6,Rw=8e-3):
    n=400; best=(0,0)
    for th in np.linspace(0,np.pi/3,7):
        for phi in(0.,.4):
            a=np.array([th,th-2*np.pi/3,th+2*np.pi/3]); d=.5+m/2*np.cos(a); d-=(d.max()+d.min())/2-.5; i=I*np.cos(a-phi); t=(np.arange(n)+.5)/n; tri=np.abs(2*t-1); idc=sum((dd>tri)*ii for dd,ii in zip(d,i)); q=np.cumsum(idc-idc.mean())/n/fs; dv=(q.max()-q.min())/C; best=max(best,(dv,np.sqrt(((idc-idc.mean())**2).mean())))
    return best
for k,I,C,N in(('L',146,24*4.7*.4,24),('F',127,20*2.2*.4,20),('M',98,16*2.2*.4,16),('S',48,12*2.2*.4,12),('XS',6,5*2.2*.4,5)):
    dv,ic=ripple(I,C*1e-6); print(f'motor {k} at {I} A: bus ripple {dv:.1f} V peak to peak, {ic:.0f} A rms in {N} capacitors = {ic/N:.1f} A each')
