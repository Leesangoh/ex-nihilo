from fk import *
import look
from look import hexc
def posed(q,D=D):
    Q={n:AT[n] for n in J}; Q.update(q); P=fk(Q); it=[]
    import re as _r
    for b,db in zip(bodies,D['bodies']):
        R,t=P[b[1]]; V=b[2]
        n=b[0]
        # crank and rod follow the elbow
        for s,k in(('left',1),('right',-1)):
            h=s[0]; e=Q[s+'_elbow']
            if n==f'elbow_crank_{h}': V=(V-[SX*k,3,1125])@rot(X,e).T+[SX*k,3,1125]
            if n==f'elbow_rod_{h}': p=np.array([0,7.184,15.41]); V=V+p@rot(X,e).T-p
        W=V@R.T+t; T=b[3]; F=np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]]); F/=np.maximum(np.linalg.norm(F,axis=1,keepdims=True),1e-9)
        s_=D['shapes'][db['shape']]; N=B(s_['normals'],'<f4').reshape(-1,3).astype(float); M=np.array(db['matrix'],float).reshape(4,4).T; N=N@M[:3,:3].T@R.T
        c=np.tile(hexc(db.get('color') or '#999999'),(len(T),1))
        for q_,f_ in zip(s_['faces'],db.get('faces') or []):
            if f_.get('color'): c[q_['first']:q_['first']+q_['count']]=hexc(f_['color'])
        it.append((W,T,c,N[T]))
    return it,P
if __name__=='__main__':
    it,_=posed(dict(right_shoulder_pitch=-34,right_shoulder_roll=-20,right_shoulder_yaw=-30,right_elbow=-106,right_wrist_yaw=-4,left_elbow=-130,left_shoulder_pitch=-20,left_shoulder_roll=15,neck_yaw=60))
    look.pics(it,['front','left','iso','right'],'WORK/tmp5931/pose.png',(620,760),[((0,-60,1250),480)]*4)
    from scipy.spatial import cKDTree
    import trimesh
    H_=[b for b in bodies if b[1]=='neck_yaw']; S_=[b for b in bodies if b[0] in('neck','torso','chest_front','chest_back','chest_wing_l','chest_wing_r')]
    print([b[0] for b in H_])
    for a in(0,30,60,70,80,90):
        P=fk({'neck_yaw':a}); worst=[]
        for s in S_:
            m=trimesh.Trimesh(s[2],s[3],process=True)
            for h in H_:
                X_,_i=trimesh.sample.sample_surface(trimesh.Trimesh(h[2],h[3],process=True),9000,seed=1); Q=pt(P,'neck_yaw',X_); bb=np.all((Q>m.bounds[0]-6)&(Q<m.bounds[1]+6),axis=1)
                if bb.any():
                    d=trimesh.proximity.signed_distance(m,Q[bb]); worst.append((round(d.max(),1),s[0],h[0]))
        print('head turn',a,sorted(worst)[-3:],'(positive = inside)')
