"""Which enamelled wire really fits in the slots of every motor, how much of it, and what that does to resistance and continuous torque.
Round wire, wound in even layers. Estimates, nothing was wound. Run: python3 magnet_wire.py -> magnet_wire.csv"""
import math as m, csv
D=[.10,.112,.125,.14,.15,.16,.17,.18,.19,.20,.212,.224,.236,.25,.265,.28,.30,.315,.335,.355,.375,.40,.425,.45,.475,.50,.53,.56,.60,.63,.67,.71,.75,.80,.85,.90,.95,1.0,1.06,1.12,1.18,1.25]     # bare diameters sold (IEC 60317)
OD=lambda d:d*1.04+.024                                         # largest diameter over grade 1 enamel, fitted to the table of IEC 60317
def places(d,Ns,tw,r0,r1,liner,gap):
    """wires of diameter d (over enamel) on one side of a tooth. The slot goes from radius r0 (narrow end) to r1"""
    n=[];j=0
    while True:
        x=liner+d/2+j*.866*d; rmin=max(r0+liner+d/2,(x+d/2+gap/2+tw/2)*Ns/m.pi); top=r1-liner-d/2-(j%2)*d/2
        k=int((top-rmin)/d+1.0001) if top>=rmin else 0
        if k<=0: return n
        n.append(k); j+=1
# name: slots, turns per tooth, groups in parallel, tooth width, slot radii, liner, gap between neighbour coils, one turn in mm, copper area per turn that the calculation used, motors in the robot
lt=lambda L,tw,tp:2*L+2*(tw+1.2+.55*(tp-tw)/2*m.pi/2)+3
def hand(r0,r1,tw,turns,L,Acu): return dict(Ns=12,t=turns,par=1,tw=tw,r0=r0,r1=r1,liner=.08,gap=.08,lt=2*L+2*1.35*m.pi*(r0+r1)/12,A=Acu/(2*12*turns))
M=dict(
 L=dict(Ns=36,t=6,par=2,tw=3.8,r0=37.8,r1=47.0,liner=.15,gap=.1,lt=65,A=1.24,q=2),
 F=dict(Ns=36,t=6,par=2,tw=3.7,r0=41.6,r1=47.6,liner=.15,gap=.1,A=.91894,q=3),M=dict(Ns=24,t=6,par=2,tw=3.9,r0=27.0,r1=31.8,liner=.15,gap=.1,A=.68344,q=11),
 S=dict(Ns=24,t=10,par=2,tw=2.9,r0=19.3,r1=23.9,liner=.15,gap=.1,A=.28513,q=7),XS=dict(Ns=12,t=24,par=1,tw=3.8,r0=12.1,r1=15.1,liner=.15,gap=.1,A=.0934,q=3),
 W=dict(Ns=12,t=21,par=1,tw=0,r0=8.0,r1=10.6,liner=.1,gap=.1,A=m.pi/4*.33**2,q=4),
 finger=dict(hand(4.75,6.75,1.0,33,4.3,18.338),q=22),palm=dict(hand(5.95,8.45,1.25,20,7.0,28.727),q=10))
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../generator/wrist_motor']
from units import U
for k in 'fmsx':
    u=U[k]; M[u['ko']]['lt']=lt(u['L'],u['tw'],u['tp'])
import calc; w=calc.unit(24); M['W'].update(tw=w['tw'],lt=2*w['lt'],r0=w['Ri']+.6,r1=w['Ri']+.6+w['hs'])
if __name__=='__main__':
    out=[]
    for k,a in M.items():
        g=lambda d:places(OD(d),a['Ns'],a['tw'],a['r0'],a['r1'],a['liner'],a['gap'])
        # fewest wires side by side whose copper is what the motor calculation assumed (97 % or more), with 5 % of the places left empty where that is possible
        pick=lambda spare:[(s,m.pi/4*d*d*s,d,g(d)) for s in range(1,13) for d in D if m.pi/4*d*d*s>=.97*a['A'] and sum(g(d))>=spare*s*a['t']]
        s,A,d,n=min(pick(1.05) or pick(1.),key=lambda x:(x[0],-x[1])); best=(A,s,d,n)
        A,s,d,n=best; R=1.72e-8*(a['Ns']/3/a['par']*a['t']*a['lt']*1e-3)/(A*1e-6)/a['par']; km=a['Ns']*a['t']*a['lt']*A*8.96e-6*1e3
        length=a['Ns']*a['t']*a['lt']*s/1e3
        out.append(dict(motor=k,motors=a['q'],slots=a['Ns'],turns_per_tooth=a['t'],groups_in_parallel=a['par'],wires_side_by_side=s,bare_diameter_mm=d,over_enamel_mm=round(OD(d),3),wires_that_fit_per_tooth_side=sum(n),needed=s*a['t'],fit='tight, no place left over' if sum(n)<1.05*s*a['t'] else 'ok',layers='+'.join(map(str,n)),
            copper_per_turn_mm2=round(A,3),assumed_before_mm2=round(a['A'],3),resistance_phase_20C_ohm=round(float(R),4),continuous_torque_factor=round(m.sqrt(A/a['A']),2),wire_length_per_motor_m=round(float(length*1.1),1),copper_per_motor_g=round(float(km*1.1),1),copper_robot_g=round(km*1.1*a['q'])))
        print(*out[-1].values())
    with open(H+'/magnet_wire.csv','w',newline='') as h: c=csv.DictWriter(h,out[0]); c.writeheader(); c.writerows(out)
