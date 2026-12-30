#!/usr/bin/env python3
"""Can the parts be put together? For each pair of parts this looks for a way to take the first out of the second with up to four straight moves, corners included,
and if that fails with a random search that also turns the part. No way out means no way in.
Soft covers (such as the neck fabric) are left out, since they stretch over the parts.

    pip install trimesh python-fcl;  python tools/assembly_check.py built.json      # the .json that `model.export` of 3D Builds writes
"""
import base64, collections, json, sys, time
import fcl, numpy as np, trimesh
from scipy.spatial.transform import Rotation as Rot
SLACK = .9                         # mm that every surface is pulled in: press fits, threads and coarse meshes do not count


def load(f):
    j=json.load(open(f)); B={}
    for b in j['bodies']:
        s=j['shapes'][b['shape']]; rb=lambda k: base64.b64decode(s[k]); v=np.frombuffer(rb('positions'),np.float32).reshape(-1,3).astype(float); r=rb('indices'); t=np.frombuffer(r,np.uint32); t=(t if len(t)%3==0 and t.max()<len(v) else np.frombuffer(r,np.uint16).astype(np.uint32)).reshape(-1,3); M=np.array(b['matrix']).reshape(4,4).T
        B[b['id'].split('#')[-1]]=trimesh.Trimesh(v@M[:3,:3].T+M[:3,3],t,process=False)
    for k in ('wr_axle_x[0]',):                                                   # one file, two pins that go in from opposite sides
        if k in B:
            m=B[k].copy(); m.merge_vertices()
            for i,q in enumerate(m.split(only_watertight=False)):                 # the retaining ring (radius 4 mm) is off while the pin moves
                c=m.bounds.mean(0); u=q.vertices.mean(0)-c; u/=np.linalg.norm(u); w=q.vertices-c; far=np.linalg.norm(w-np.outer(w@u,u),axis=1)>3.7
                B[f'{k}/{i}']=trimesh.Trimesh(q.vertices,q.faces[~far[q.faces].any(1)],process=False)
    return B


AX=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)
def axes(m):
    """own directions of the part: the most common normals of its flat faces, both ways"""
    n=np.round(m.face_normals,2); u,i=np.unique(n,axis=0,return_inverse=True); w=np.bincount(i.ravel(),m.area_faces); o=[u[k]/np.linalg.norm(u[k]) for k in w.argsort()[::-1][:4] if np.linalg.norm(u[k])>.5]; D=[]
    for d in [*o,*[-x for x in o],*AX]:
        if not any(abs(d@e)>.999 and d@e>0 for e in D): D.append(d)
    return D


def shrunk(m):
    v, i = np.unique(np.round(m.vertices, 3), axis=0, return_inverse=True); f = i.ravel()[m.faces]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; m = trimesh.Trimesh(v, f, process=False); return m.vertices - SLACK * np.asarray(m.vertex_normals), m.faces


OBJ = {}
def obj(k):
    if k not in OBJ: v,f=shrunk(B[k]); g=fcl.BVHModel(); g.beginModel(len(v),len(f)); g.addSubModel(v,f); g.endModel(); OBJ[k]=(fcl.CollisionObject(g,fcl.Transform()),v.min(0),v.max(0),v.shape[0])
    return OBJ[k]
RQ=fcl.CollisionRequest(num_max_contacts=1)
def hits(a,k,t):
    o,lo,hi,_=obj(a); q,l2,h2,_=obj(k)
    if (lo+t>h2).any() or (hi+t<l2).any(): return False
    o.setTransform(fcl.Transform(np.eye(3),np.asarray(t,float))); r=fcl.CollisionResult(); n=fcl.collide(o,q,RQ,r); o.setTransform(fcl.Transform()); return n>0
def leave(a,rest,depth=3,step=2.5,goal=260.,group=None):
    """way out of the part (or group of parts moving together) a by at most `depth` straight moves. Returns list of moves or None and what stops the best try"""
    A=group or [a]; rest=[k for k in rest if k not in A]; base=[(x,k) for x in A for k in rest if hits(x,k,(0,0,0))]; skip=set(base)
    def free(t):
        for x in A:
            for k in rest:
                if (x,k) in skip and np.linalg.norm(t)<4: continue
                if hits(x,k,t): return k
        return None
    dirs=[np.round(d,3) for d in AX]+[d for x in A[:1] for d in axes(B[x])[:6] if np.abs(d).max()<.995]; seen=set(); front=[(np.zeros(3),[])]; stop=collections.Counter()
    for lev in range(depth):
        nxt=[]
        for t0,mv in front:
            for d in dirs:
                if mv and abs(mv[-1][0]@d)>.9: continue
                s=0; t=t0
                while True:
                    s+=step; t=t0+d*s; b=free(t)
                    if b: stop[b]+=1 if s<=2*step else 0; break
                    if np.linalg.norm(t)>goal: return [(m.round(2).tolist(),float(x)) for m,x in mv]+[(d.round(2).tolist(),float(s))],None
                    key=tuple((t//8).astype(int))
                    if lev<depth-1 and key not in seen and (s/step)%4==0: seen.add(key); nxt.append((t,mv+[(d,s)]))
        front=nxt[:400]
    return None,[k for k,_ in stop.most_common(4)]


def coll(a,rest,c,t,q):
    o,lo,hi,_=obj(a); R=Rot.from_quat(q).as_matrix(); T=c+t-R@c;  o.setTransform(fcl.Transform(R,T)); hit=None
    for k in rest:
        r=fcl.CollisionResult()
        if fcl.collide(o,obj(k)[0],RQ,r)>0: hit=k; break
    o.setTransform(fcl.Transform()); return hit
def escape(a,rest,n=25000,sec=45,seed=0,goal=170.):
    """tree of small moves and turns (3 mm, 4 degrees) from the built place outwards"""
    r=np.random.default_rng(seed); c=B[a].bounds.mean(0); size=np.linalg.norm(np.ptp(B[a].bounds,axis=0)); w=min(size/2,60.); X=[np.zeros(6)]; Pn=[-1]; t0=time.time(); A=np.zeros((n+2,6)); m=1; best=0
    while m<n and time.time()-t0<sec:
        g=np.zeros(6)
        if r.random()<.5: d=r.normal(size=3); g[:3]=d/np.linalg.norm(d)*r.uniform(5,goal*1.3); g[3:]=r.normal(size=3)*.35*w
        else: d=r.normal(size=3); g[:3]=A[r.integers(m),:3]*1.0+d*12; g[3:]=r.normal(size=3)*.8*w
        i=int(((A[:m]-g)**2).sum(1).argmin())
        for _ in range(12):                                                       # goes on in the same direction as long as it is free
            v=g-A[i]; L=np.linalg.norm(v)
            if L<1.5: break
            s=A[i]+v/L*min(3.,L); q=Rot.from_rotvec(s[3:]/w).as_quat()
            if coll(a,rest,c,s[:3],q): break
            A[m]=s; Pn.append(i); i=m; m+=1; best=max(best,np.linalg.norm(s[:3]))
            if np.linalg.norm(s[:3])>goal:
                p=[]; j=i
                while j>0: p.append(A[j].copy()); j=Pn[j]
                p=np.array(p[::-1]); return p,w,m
            if m>=n: break
    return None,best,m

PAIRS=[('m_fw','torso'),('waist_crank','torso'),('m_m[4]','torso'),('ring_50[0]','torso'),('m_m[0]','abdomen'),('waist_cross','abdomen m_m[0]'),('torso','waist_cross abdomen m_m[0]'),('m_s[0]','pelvis'),('m_f[0]','pelvis'),('hip_link_l','m_f[0] pelvis'),('hip_cup_l','hip_link_l'),('m_m[1]','hip_link_l hip_cup_l'),('hip_yaw_tube_l','hip_cup_l'),('m_s[1]','hip_yaw_tube_l'),('m_s[1]','thigh_l'),
 ('l_front_l','thigh_l'),('knee_crank_l','thigh_l'),('knee_rod_l[0]','thigh_l'),('needle_15[2]','thigh_l'),('needle_15[3]','thigh_l'),('knee_axle_l','thigh_l'),('knee_axle_l','knee_lever_l'),('knee_lever_l','shin_l'),('knee_lever_l','thigh_l'),('m_m[2]','shin_l'),('m_s[2]','shin_l'),('ankle_ball_l','shin_l'),('ankle_post_l','ankle_ball_l'),('foot_l','ankle_post_l foot_frame_l'),('ankle_post_l','foot_l'),('ank_bell_p_l','shin_l'),('ank_bell_r_l','shin_l'),('ank_crank_p_l','shin_l'),('ank_crank_r_l','shin_l'),('ank_rod_p_l','shin_l'),('ank_rod_r_l','shin_l'),('ank_link_p_l','shin_l'),('ank_link_r_l','shin_l'),('pin_8d[0]','shin_l'),('pin_12[0]','shin_l'),('pin_10[0]','shin_l'),
 ('shoulder_ball_l','shoulder_neck_l'),('m_m[3]','shoulder_ball_l'),('shoulder_cap_l','shoulder_ball_l'),('arm_plate_l','shoulder_ball_l shoulder_neck_l m_m[3]'),('arm_back_l','shoulder_ball_l arm_plate_l'),('arm_top_l','shoulder_ball_l'),('m_s[3]','arm_top_l'),('ring_70[4]','arm_top_l'),('ring_70[4]','upper_arm_l'),('m_s[3]','upper_arm_l'),('m_ml','upper_arm_l'),('elbow_crank_l','upper_arm_l'),('elbow_rod_l[0]','upper_arm_l'),('elbow_rod_l[1]','upper_arm_l'),('elbow_lever_l','upper_arm_l'),('elbow_axle_l','upper_arm_l'),('elbow_axle_l','elbow_lever_l'),('needle_10[0]','upper_arm_l'),('needle_10[1]','upper_arm_l'),('elbow_lever_l','forearm_l'),
 ('m_xs_l','forearm_l'),('wr_guide[0]','forearm_l'),('wr_carrier[0]','forearm_l'),('wr_guide[0]','wrist_sleeve_l'),('ball_35[0]','forearm_l'),('ball_35[0]','wr_guide[0]'),('motor_w_p[0]','wr_carrier[0]'),('wr_piston[0]','wr_guide[0]'),('wr_rod_p[0]','wr_guide[0]'),('wr_rod_p[0]','wrist_sleeve_l'),('wrist_ball_l','wrist_sleeve_l'),('hand_ball_l','wrist_ball_l'),('wrist_sleeve_l','forearm_l'),('wr_axle_x[0]/0','wrist_sleeve_l'),('wr_axle_x[0]/1','wrist_sleeve_l'),('wr_axle_y[0]','hand_ball_l'),
 ('neck_can','torso'),('m_xs','neck_can'),('neck_post','neck_hub'),('head','neck_post'),('power_box','torso'),('battery_case','torso'),('computer_tray','torso'),('computer','torso'),('air_fans','torso'),
 ('ankle_ball_l','ankle_ear[0]'),('ankle_ball_l','ankle_ear[1]'),('ankle_ear[0]','shin_l'),('ankle_ear[1]','shin_l'),('ankle_ball_l','ankle_post_l'),('ankle_post_ear[0]','ankle_post_l'),('ankle_post_l','foot_l'),('calf_cover_l','shin_l'),('waist_pin[0]','torso waist_cross'),('waist_pin[1]','torso waist_cross'),
 ('ank_bell_p_l','shin_l'),('ank_bell_r_l','shin_l'),('ank_crank_p_l','shin_l'),('ank_crank_r_l','shin_l'),('ank_link_p_l','shin_l'),('ank_link_r_l','shin_l'),('ank_rod_p_l','shin_l'),('ank_rod_r_l','shin_l'),('m_s[2]','shin_l'),('l_body[0]','thigh_l'),('l_front_l','thigh_l'),('needle_10[0]','upper_arm_l'),('needle_10[1]','upper_arm_l'),('m_ml','upper_arm_l'),('ring_50_spacer[0]','torso')]


if __name__ == "__main__":
    B = load(sys.argv[1]); bad = 0
    for a, r in dict.fromkeys(PAIRS):
        if a not in B or any(k not in B for k in r.split()): print(a, r, "not in this model"); continue
        p, b = leave(a, r.split(), step=2.)
        if p: print(f"{a:18s} out of {r:28s}", "  ".join(f"{m} {s:.0f} mm" for m, s in p), flush=True); continue
        for seed in range(4):                                                     # random search: a miss in one try proves nothing
            p, w, _ = escape(a, r.split(), sec=60, seed=seed)
            if p is not None: break
        bad += p is None; print(f"{a:18s} out of {r:28s}", "NO WAY" if p is None else f"with turning, up to {np.degrees(np.linalg.norm(p[:, 3:], axis=1).max() / w):.0f} degrees", flush=True)
    print(bad, "pairs without a way")
