from fk import *
import trimesh
HJ=json.load(open('WORK/humanoid/hand/hand_joints.json')); FM=json.load(open('WORK/humanoid/actuators_family.json'))['units_list']; L_=json.load(open('WORK/humanoid/actuator_L.json'))
C=np.array([[0,-1,0],[1,0,0],[0,0,1.]])   # CAD (left, back, up) -> robot (forward, left, up)
sole=min(b[2][:,2].min() for b in bodies); print('lowest point',sole)
UNIT=dict(hip_pitch='F',hip_roll='M',hip_yaw='S',knee='L',ankle_pitch='M',ankle_roll='S',waist_yaw='S',waist_roll='M',waist_pitch='F',neck_yaw='XS',shoulder_pitch='M',shoulder_roll='M',shoulder_yaw='S',elbow='M',wrist_yaw='XS',wrist_pitch='W',wrist_side='W')
BEAR={'hip_pitch':(98,265,'motor bearing alone'),'hip_roll':(173,189,'motor bearing alone passes with little room; needle bearing 15x28x13 at the far side shares the load'),'hip_yaw':(173,38,'thin ring bearing, 70 mm bore, around the motor output carries it; motor only turns'),'knee':(None,None,'15 mm knee axle, two needle bearings 15x28x13, steel plate and shin lug on both sides. The motor drives through a crank and two straight rods on opposite sides, so with an even share it sees almost no side pull; with a 60 to 40 share about 4.9 kN side pull at 300 Nm, and the tilting load the L unit allows is not given'),
'ankle_pitch':(39,None,'steel cross, 12 mm pin in two PTFE bushes held by two shin lugs; the motor only drives a crank'),'ankle_roll':(125,None,'steel cross, 12 mm pin in two PTFE bushes in the ankle post; the motor only drives a crank'),'waist_yaw':(173,38,'ring bearing, 70 mm bore, in the waist; motor only turns'),'waist_roll':(173,189,'motor bearing alone passes with little room; ring bearing, 70 mm bore, shares the load'),'waist_pitch':(80,None,'waist cross and the two chest lugs with their own bearings; the motor drives through a crank and one rod'),
'neck_yaw':(3,11,'motor bearing alone'),'shoulder_pitch':(67,189,'motor bearing alone; ring bearing, 50 mm bore, shares the load'),'shoulder_roll':(67,189,'motor bearing alone; ball bearing 30x42x7 at the far side shares the load'),'shoulder_yaw':(50,None,'ring bearing, 70 mm bore, round the motor output carries it; motor only turns'),
'elbow':(None,None,'10 mm elbow axle, two needle bearings 10x14x12, steel fork on both sides. The motor drives through a crank and two straight rods on opposite sides; with a 60 to 40 share about 3.7 kN side pull at 158 Nm'),'wrist_yaw':(22,None,'thin ball bearing 35x44x5 near the lower end of the forearm, 110 mm from the motor bearing; the pair takes the tilting load as about 200 N on each'),'wrist_pitch':(8,None,'two 5 mm pins in PTFE bushes 5x7 between the two arms of the cuff and the steel cross; the motors only push and pull rods'),'wrist_side':(8,None,'one 5 mm pin in two PTFE bushes 5x7 in the steel cross; the motors only push and pull rods')}
def props(bs):
    m=0; c=np.zeros(3); parts=[]
    for n,l,V,T,g,f in bs:
        W=V@C.T/1000; tm=trimesh.Trimesh(W,T,process=True); kg=g/1000
        if tm.volume<0: tm.invert()
        if tm.volume<1e-10: continue
        q=tm.mass_properties; I=np.array(q['inertia'])*kg/q['mass']; parts.append((kg,np.array(q['center_mass']),I)); m+=kg
    c=sum(k*x for k,x,_ in parts)/m; I=np.zeros((3,3))
    for k,x,i in parts: d=x-c; I+=i+k*((d@d)*np.eye(3)-np.outer(d,d))
    return m,c,I
def rnd(a,n=6): return [round(float(x),n) for x in np.ravel(a)]
def capsule(bs,o,axis=2,cover=.97):
    P=np.concatenate([b[2] for b in bs])@C.T/1000-o; ax=[i for i in range(3) if i!=axis]; ctr=(np.percentile(P[:,ax],1,0)+np.percentile(P[:,ax],99,0))/2
    r=float(np.quantile(np.linalg.norm(P[:,ax]-ctr,axis=1),cover)); a,b=P[:,axis].min(),P[:,axis].max()
    if b-a<2*r: q=np.zeros(3); q[ax]=ctr; q[axis]=(a+b)/2; return dict(type='sphere',radius=round(max(r,(b-a)/2),4),center=rnd(q,4))
    p=np.zeros((2,3)); p[:,ax]=ctr; p[0,axis]=a+r; p[1,axis]=b-r; return dict(type='capsule',radius=round(r,4),from_=rnd(p[0],4),to=rnd(p[1],4))
def box(bs,o,lo=1,hi=99):
    P=np.concatenate([b[2] for b in bs])@C.T/1000-o; a,b=np.percentile(P,lo,0),np.percentile(P,hi,0); return dict(type='box',center=rnd((a+b)/2,4),half_size=rnd((b-a)/2,4))
def org(n): return np.zeros(3) if n=='pelvis' else C@np.array(J[n][2],float)/1000
O={'pelvis':C@np.array([0,0,830.])/1000,**{n:org(n) for n in J}}
G=lambda n,only=None:[b for b in bodies if b[1]==n and (only is None or any(b[0].startswith(x) for x in only))]
hm=sum(l['mass_g'] for l in HJ['links'].values()); extra=0.05
out=dict(what='humanoid links and joints from the drawn CAD', all_figures='calculated estimates, nothing measured', cad_version='VERSION', hand_version=HJ['version'],
 units='m, kg, kg m2, rad unless the key says deg, Nm', frame='x forward, y left, z up. Origin on the floor under the pelvis, all joints at zero, legs straight, arms hanging with the palms facing back... see zero_pose', links=[], joints=[], closed_loops=[])
out['zero_pose']='All joints 0. Every link frame sits at its joint point and is parallel to the robot frame at zero. Positive angles turn right-handed about axis. Elbow bends forward with negative angles, knee bends back with positive angles, hip pitch negative lifts the leg forward.'
out['frame']='x forward, y left, z up. Origin on the floor under the pelvis at zero pose'
def shapes(n,o):
    k=n.replace('left_','').replace('right_','')
    if k=='pelvis': return [box(G(n,['pelvis','hip_knit','m_f']),o)]
    if k=='waist_pitch':
        t=G(n,['torso','chest']); up=[[b[0],b[1],b[2][b[2][:,2]>1180],b[3]] for b in t]; lo=[[b[0],b[1],b[2][b[2][:,2]<=1180],b[3]] for b in t]; return [box(up,o),box(lo,o)]
    if k=='neck_yaw': return [capsule(G(n),o,cover=.9)]
    if k=='ankle_roll': return [box(G(n,['foot','sole']),o,0,100)]
    if k=='hip_yaw': return [capsule(G(n,['thigh_l','thigh_r','thigh_plate','knee_knit']),o,cover=.9)]
    if k=='knee': return [capsule(G(n,['shin']),o,cover=.9)]
    if k=='waist_yaw': return [capsule(G(n,['waist_knit']) or G(n),o,cover=.9)]
    if k in('waist_roll','hip_roll','wrist_pitch','ankle_pitch'): return []
    if k=='hip_pitch': return [box(G(n,['hip_seat']),o)]
    if k=='shoulder_pitch': return [capsule(G(n,['shoulder_ball']),o)]
    return [capsule(G(n),o,cover=.93)]
import os
from legdrive import K as _K,E_ as _E,sinth,force
def sf(n):
    f='WORK/cad-5931/project/'+n+'.stress.txt'
    if not os.path.exists(f): f='WORK/sft/old/'+n+'.stress.txt'
    return float(json.load(open(f)).get('safety') or 0) if os.path.exists(f) else None
SFS=json.load(open('WORK/cadgen/sf.json')) if os.path.exists('WORK/cadgen/sf.json') else {}
def _st(d,T,w,txt,rng):
    n=max(w,key=lambda k:-w[k]); s=w[n]
    return (txt,dict(at_factor_2=round(min(T,T*s/2),0),at_factor_1p3=round(min(T,T*s/1.3),0),weakest_part=n,factor_at_motor_peak=round(s,2),basis='calculated stress in the drawn parts, 4340 steel at 1080 MPa yield (elbow crank: 18Ni300 at 1600 MPa), worst bend angle, one rod taking 60 % of the couple. Not measured. Steady load, no fatigue figure',joint_torque_per_motor_torque='1.0 at every angle (two parallel cranks), friction not counted',rod_force_N_per_Nm={str(q):round(force(d,1,q),1) for q in rng}))
STRUCT={}
if SFS: STRUCT=dict(knee=_st(_K,300,SFS['knee'],'L unit in the thigh, crank and two straight rods 24.5 mm from the axis on opposite sides, 1:1',(0,30,60,90,120)),elbow=_st(_E,158,SFS['elbow'],'M motor across the upper arm, crank and two straight rods 17 mm from the axis on opposite sides, 1:1',(0,-30,-60,-90,-120)))
names=['pelvis']+list(J)
# drives that are not 1:1: motor degrees per joint degree = joint torque per motor torque, friction not counted
import sys as _s; _s.path.insert(0,'WORK/tmp7')
import math as _m
from scipy.optimize import brentq as _bq
import ak as _ak
def _wphi(t):
    PH,PS=_m.radians(32.9),_m.radians(20); c0=np.array([28.5*_m.cos(PH),138+28.5*_m.sin(PH)]); p0=np.array([40*_m.cos(PS),40*_m.sin(PS)]); L=np.linalg.norm(c0-p0)
    # joint frame: the waist cross stands still, the chest with the motor leans forward by t about the joint axis; seen from the chest the cross turns by the opposite angle
    a=_m.radians(20)-_WS*_m.radians(t); P=40*np.array([_m.cos(a),_m.sin(a)]); C_=np.array([0,138.]); f=lambda x:np.linalg.norm(C_+28.5*np.array([_m.cos(x),_m.sin(x)])-P)-L
    return P,f
_WS=1
def _wtab(ts,h=.25):
    out={}; x=_m.radians(32.9); ph={}
    for seq in(np.arange(0,60.6,h),np.arange(0,-20.6,-h)):
        x=_m.radians(32.9)
        for t in seq: P,f=_wphi(t); x=_bq(f,x-.06,x+.06); ph[round(t,3)]=_m.degrees(x)
    for t in ts:
        a,b=max(t-h,-20.5),min(t+h,60.5); out[t]=round(abs((ph[round(b,3)]-ph[round(a,3)])/(b-a)),3)
    return out
def _atab(f,ts,h=.5): return {t:round(float((f(t+h)-f(t-h))/(2*h)),3) for t in ts}
RT=dict(waist_pitch=_wtab((-20,-10,0,10,20,30,40,50,60)),ankle_pitch=_atab(_ak.phiP,(-40,-30,-20,-10,0,10,20,30,35)),ankle_roll=_atab(_ak.phiR,(-20,-10,0,10,20)))
DRV=dict(waist_pitch='F motor across the belly, crank 28.5 mm, one straight rod, 40 mm arm on the waist cross',ankle_pitch='M motor upright in the calf, crank 22 mm, short link, bell crank 22/24 mm, long rod in front of the shin to 24 mm in front of the ankle; the rod end lies on the roll axis, so roll does not move it',ankle_roll='S motor in the calf, crank 20 mm, short link, bell crank 20/21 mm, long rod to a ball 21 mm outside the ankle on the pitch axis; with pitch and roll together the motor needs up to 5 deg more or less than the table says')
CAP=dict(waist_pitch={t:300 for t in RT['waist_pitch']},ankle_pitch={t:round(min(200,7000*.024*_m.cos(_m.radians(t)))) for t in RT['ankle_pitch']},ankle_roll={t:48 for t in RT['ankle_roll']})
CAPT=dict(waist_pitch='rod, crank, cross and the waist roll bearing are tested at 300 Nm; keep the motor below this',ankle_pitch='keeps the long rod at or below 7 kN, the load of the stress tests',ankle_roll='stress tests are at 48 Nm of the motor')
def geared(base,tq,sp,ri):
    t=RT[base]; lo=min(t.values()); r0=t[0]; cap=CAP[base]; q={k:(round(min(v*lo,min(cap.values()) if k.startswith('cont') else max(cap.values())),1) if isinstance(v,(int,float)) else v) for k,v in tq.items()}
    q['note']='at the joint, at the angle with the smallest ratio; use ratio_by_deg for other angles'+('; the top value is also cut by structure_cap_by_deg_Nm')
    s_={k:(round(v/r0,1)) for k,v in sp.items()}; return q,s_,round(ri*r0*r0,4),dict(ratio_by_deg={str(k):v for k,v in t.items()},ratio_meaning='motor angle per joint angle, equals joint torque per motor torque; speed_rad_s and reflected_inertia are given at joint angle 0, divide speed by the ratio and use the motor value times ratio squared elsewhere',structure_cap_by_deg_Nm={str(k):v for k,v in cap.items()},structure_cap_why=CAPT[base],motor_values=dict(torque_Nm=tq,speed_rad_s=sp,reflected_inertia=ri))
tot=0
def hand_links(side,o):
    k=1 if side=='left' else -1; ls=[]; js=[]
    # palm frame (CAD hand): +Z to fingers, palm -Y, thumb -X. On the body at zero: rotated 180 deg about CAD x
    A=np.array([[1,0,0],[0,-1,0],[0,0,-1.]]); Mi=np.diag([-1,1,1.]) if k<0 else np.eye(3)
    S=C@Mi@A   # hand palm frame vector -> robot frame (contains the mirror for the right hand)
    def conv(I): return S@I@S.T
    # frames of every hand link are written parallel to the robot frame at zero as well
    T={'palm':(np.eye(3),np.zeros(3))}
    def Rq(q):
        w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    for j in HJ['joints']:
        R,t=T[j['parent']]; Rc=R@Rq(j['quat_wxyz_at_zero']); tc=t+R@np.array(j['origin_in_parent_mm']); T[j['child']]=(Rc,tc)
    for n,l in HJ['links'].items():
        R,t=T[n]; i=l['inertia_about_com_gmm2']; I=np.array([[i['xx'],i['xy'],i['xz']],[i['xy'],i['yy'],i['yz']],[i['xz'],i['yz'],i['zz']]],float)*1e-9
        m=l['mass_g']/1000; c=np.array(l['com_mm'],float)
        if n=='palm':
            s=(m+extra)/m; m+=extra; I=I*s
        ls.append(dict(name=f'{side}_{n}' if n!='palm' else side+'_wrist_side',mass=round(m,4),com=rnd(S@(R@c)/1000,5),inertia_about_com=dict(zip(('xx','yy','zz','xy','xz','yz'),rnd([(conv(R@I@R.T))[a] for a in((0,0),(1,1),(2,2),(0,1),(0,2),(1,2))],9))),frame_origin_at_zero=rnd(o+S@t/1000,5)))
    for j in HJ['joints']:
        Rp,tp=T[j['parent']]; Rc,tc=T[j['child']]; a=S@(Rc@np.array(j['axis_in_child'],float))
        if k<0: a=-a      # axial vector under a mirror
        if np.linalg.det(S)<0 and k>0: a=-a
        d=dict(name=f"{side}_{j['name']}",parent=f"{side}_{j['parent']}" if j['parent']!='palm' else side+'_wrist_side',child=f"{side}_{j['child']}",origin_in_parent=rnd(S@(tc-tp)/1000,5),axis=rnd(a,5),limits_deg=j['limits_deg'],driven=j['driven'])
        for q in('motor','torque_Nm','speed_rad_s','max_speed_rad_s','reflected_inertia_kgm2','reflected_inertia','follows','curve_curl_to_end_deg'):
            if q in j: d[q]=j[q]
        js.append(d)
    return ls,js
HL=[]
for n in names:
    o=O[n]; base=n.replace('left_','').replace('right_','')
    if base=='wrist_side':
        side=n.split('_')[0]; ls,js=hand_links(side,o); w=np.array([b[2] for b in G(n)][0]); P=[b for b in bodies if b[1]==n and b[0].startswith(('palm_shell','thumb_post','thumb_muscle'))]
        for l in ls:
            if l['name']==n: l['collision']=[box([b for b in P if b[0].startswith('palm_shell')],o,2,98)]
            else:
                nm=l['name'].split('_',1)[1]; f_,part=nm.split('_'); mp={'knuckle':['root'],'proximal':['base'],'middle':['bone','mid_'],'distal':['tip'],'root':['post','muscle']}[part]
                if f_=='thumb': mp={'proximal':['base'],'middle':['mid_'],'distal':['tip'],'root':['post','muscle']}[part]
                l['_c']=(f_,mp)
        out['links']+=ls; HL+=js; tot+=sum(l['mass'] for l in ls)
    else:
        m,c,I=props(G(n)); tot+=m
        out['links'].append(dict(name=n,mass=round(m,4),com=rnd(c-o,5),inertia_about_com=dict(zip(('xx','yy','zz','xy','xz','yz'),rnd([I[a] for a in((0,0),(1,1),(2,2),(0,1),(0,2),(1,2))],7))),frame_origin_at_zero=rnd(o,5),collision=shapes(n,o),parts=sorted(set(b[0] for b in G(n)))))
    if n!='pelvis':
        u=UNIT[base]; p=J[n][0] or 'pelvis'; b_=BEAR[base]
        if u=='W':
            w_=FM['W']['at_wrist']; ax_='pitch' if base=='wrist_pitch' else 'side'
            g_=lambda s_,q_:w_[q_][s_]; ky='pitch_at' if ax_=='pitch' else 'side_at_pitch_0'
            tq=dict(peak_3s=11.0,ten_s=g_(ky,'ten_s_Nm')['60' if ax_=='pitch' else '35'],continuous_60C_case=g_(ky,'continuous_Nm')['60' if ax_=='pitch' else '35'],note='smallest value over the whole '+ax_+' range'+('' if ax_=='pitch' else ' with pitch 0; less when the hand is also pitched, see torque_by_deg')+'; peak cut to 11'); sp=w_['speed_rad_s'][ax_]; ri=w_['reflected_inertia'][ax_]; fr=.2
        elif u=='L': tq=dict(peak=300,peak_s=6,ten_s=258,continuous_60C_case=90,note='ten_s is the 120 A drive limit; continuous needs the thigh as heat sink; 90 Nm is for a 120 C winding, case temperature is not given for this unit'); sp=dict(no_load=15.7,at_peak=12.1); ri=.38; fr=1.5
        else:
            f=FM[u]; tq=dict(peak_3s=f['torque_Nm']['peak_3s'],ten_s=f['torque_Nm']['ten_s'],continuous_60C_case=f['torque_Nm']['continuous_on_limb']); sp=f['speed_rad_s']; ri=f['reflected_inertia']; fr=f.get('friction_guess_Nm')
        gx=None
        if base in RT: tq,sp,ri,gx=geared(base,tq,sp,ri)
        d=dict(name=n,parent=p,child=n,origin_in_parent=rnd(o-O[p],5),axis=rnd(C@J[n][1],3),limits_deg=[round(x,1) for x in LIM[n]],actuator=u,torque_Nm=tq,speed_rad_s=sp,reflected_inertia=ri,friction_guess_Nm=fr,
          bending_load=dict(load_Nm=b_[0],motor_allows_Nm=b_[1],carried_by=b_[2]))
        if gx: d['drive']=DRV[base]; d['transmission']=gx
        if base=='wrist_yaw': d['drive']='XS motor in the upper forearm, 1:1. Its output turns a frame that carries the two W motors, the piston housing and the cuff'
        if u=='W':
            d['drive']='two hollow W motors side by side in the turning part of the forearm. Each moves a 6 mm screw through its middle; a piston and a 74.9 mm rod go to the hand, 13 mm in front of the wrist centre. Both together: pitch, opposite: side'
            d['torque_by_deg']={k:({q:v for q,v in w_[k].items() if q.startswith(ax_)}) for k in('peak_3s_Nm','ten_s_Nm','continuous_Nm')}; d['torque_by_deg']['note']='this axis alone, both motors helping; side at the listed pitch angle where the key says so'
            d['rod_force_N']=dict(peak_3s=870,ten_s=FM['W']['force_N']['ten_s'],continuous=FM['W']['force_N']['continuous_60C_case']); d['rod_model']=FM['W']['rod_model']; d['shared_with']='wrist_side' if ax_=='pitch' else 'wrist_pitch'
            d['motor_turns_per_joint_turn_at_0']=w_['motor_turns_per_joint_turn'][ax_]
        if base in STRUCT: d['drive'],d['structure_limit_Nm']=STRUCT[base]
        if base in('wrist_pitch','wrist_side'): d['combined_limit']='abs(wrist_pitch deg) + 1.2 * abs(wrist_side deg) <= 62'
        out['joints'].append(d)
# collision of finger links from the drawn parts
for l in out['links']:
    if '_c' in l:
        f_,mp=l.pop('_c'); side=l['name'].split('_')[0]; h=side[0]; bs=[b for b in bodies if b[0].endswith('_'+h) and any(b[0].startswith(f_+'_'+x) for x in mp)]
        o=np.array(l['frame_origin_at_zero']); P=np.concatenate([b[2] for b in bs])@C.T/1000-o
        c0=P.mean(0); u,s,vt=np.linalg.svd(P-c0,full_matrices=False); a=vt[0]; t=(P-c0)@a; r=np.quantile(np.linalg.norm((P-c0)-t[:,None]*a,axis=1),.9)
        l['collision']=[dict(type='capsule',radius=round(float(r),4),from_=rnd(c0+a*min(t.min()+r,0),4),to=rnd(c0+a*max(t.max()-r,0),4),note='drawn pose, fingers slightly bent (grip 16 deg)')]
out['joints']+=HL
out['combined_limits']=[dict(joints=[s+'_wrist_pitch',s+'_wrist_side'],rule='abs(pitch_deg) + 1.2 * abs(side_deg) <= 62',why='the range the wrist drive and the hand were checked in; no contact inside it') for s in('left','right')]
out['total_mass']=round(tot,3)
out['mass_note']='The big knit covered shells (torso, thigh, shin, upper arm, forearm, head, cloth and rubber fills) are drawn as solids but counted with an assumed hollow weight; as drawn solids they would weigh far more. The load carrying parts of hips, shoulders, waist, ankles and the turning part of the forearm with the wrist drive are counted as drawn.'
if __name__=='__main__':
    import sys
    s=json.dumps(out,ensure_ascii=False,indent=1).replace('"from_"','"from"').replace('VERSION',sys.argv[1] if len(sys.argv)>1 else '?')
    open('WORK/humanoid/cad_links.json','w').write(s); print('links',len(out['links']),'joints',len(out['joints']),'mass',out['total_mass'])
