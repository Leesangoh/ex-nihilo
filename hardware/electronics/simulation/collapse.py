"""What happens to the standing robot when power is lost: windings open, or windings shorted (passive braking)."""
import mujoco,numpy as np,json
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..',''); m=mujoco.MjModel.from_xml_path(R+'training/robot/whole.xml'); m.opt.timestep=.001; m.opt.integrator=mujoco.mjtIntegrator.mjINT_IMPLICITFAST
A={j['name']:j.get('actuator') for j in json.load(open(R+'hardware/robot/cad_links.json'))['joints']}
D=dict(L=(197,123),F=(120,128),M=(76.5,90),S=(7.9,43),XS=(1.86,42))   # shorted motor at the joint: Nms/rad when slow, most torque in Nm
J=[(m.joint(i).name,m.jnt_dofadr[i],m.jnt_qposadr[i],D[A[m.joint(i).name]]) for i in range(m.njnt) if A.get(m.joint(i).name) in D]; Q={n:p for n,_,p,_ in J}
g0,b0,dd=m.actuator_gainprm.copy(),m.actuator_biasprm.copy(),m.dof_damping.copy(); at=[(i,m.jnt_qposadr[m.actuator_trnid[i,0]]) for i in range(m.nu)]; hb=m.body('waist_pitch').id
for g in range(m.ngeom):
    if m.geom_bodyid[g]==0 and m.geom(g).name!='floor': m.geom_contype[g]=m.geom_conaffinity[g]=0
for b in range(1,m.nbody):                                                  # everything can hit the floor
    for g in range(m.body_geomadr[b],m.body_geomadr[b]+m.body_geomnum[b]):
        if m.body(b).name.split('_')[0] in('pelvis','waist','left','right','neck'): m.geom_conaffinity[g]|=8
def run(mode,pose,T=6,push=0.):
    m.actuator_gainprm[:]=g0; m.actuator_biasprm[:]=b0; m.dof_damping[:]=dd; d=mujoco.MjData(m)
    for s in('left','right'):
        for k,v in zip(('hip_pitch','knee','ankle_pitch'),pose): d.qpos[Q[f'{s}_{k}']]=v
        d.qpos[Q[f'{s}_shoulder_roll']]=.2 if s=='left' else -.2
    d.qpos[2]=2; mujoco.mj_forward(m,d); fz=[d.geom_xpos[g][2]-abs(d.geom_xmat[g].reshape(3,3)[2])@m.geom_size[g] if m.geom_type[g]==6 else d.geom_xpos[g][2]-m.geom_rbound[g] for g in range(m.ngeom) if 'ankle_roll' in m.body(m.geom_bodyid[g]).name]
    d.qpos[2]-=min(fz)-.0; q0=d.qpos.copy(); h=int(1/m.opt.timestep)
    for i in range(h//5):                                                    # joints held stiff while the soles settle
        mujoco.mj_step(m,d); z,vz=d.qpos[2],d.qvel[2]; d.qpos[:]=q0; d.qvel[:]=0; d.qpos[2]=z; d.qvel[2]=vz*.98
    m.actuator_gainprm[:]=0; m.actuator_biasprm[:]=0; d.qvel[0]+=push; h0=d.xpos[hb][2]+.35; o=[]; vk=vh=0
    for i in range(int(T/m.opt.timestep)):
        if mode=='short':
            for _,v,_,(c,tb) in J: m.dof_damping[v]=dd[v]+c/(1+(d.qvel[v]*c/(2*tb))**2)
        mujoco.mj_step(m,d); v6=np.zeros(6); mujoco.mj_objectVelocity(m,d,mujoco.mjtObj.mjOBJ_BODY,hb,v6,0); w=v6[3:]+np.cross(v6[:3],d.xmat[hb].reshape(3,3)@[0,0,.35]); top=(d.xpos[hb]+d.xmat[hb].reshape(3,3)@[0,0,.35])[2]
        vk=max(vk,abs(d.qvel[m.joint('left_knee').dofadr[0]])); o.append((i*m.opt.timestep,top,np.linalg.norm(w)))
    o=np.array(o); f=lambda x: next((round(float(a),2) for a,b,_ in o if b<x*h0),None)
    return dict(chest_top=round(float(h0),2),s_to_70pct=f(.7),s_to_35pct=f(.35),fastest_m_s=round(float(o[:,2].max()),2),knee_rad_s=round(float(vk),1),end=round(float(o[-1,1]),2))
if __name__=='__main__':
    for n,p in dict(stand=(-.15,.3,-.15),squat=(-1.0,1.6,-.6)).items():
        for mode in('open','short'):
            for q in(.1,-.1): print(n,mode,'push',q,run(mode,p,push=q),flush=True)
