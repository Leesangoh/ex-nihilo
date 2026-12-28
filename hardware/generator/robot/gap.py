exec(open('checks.py').read().split("for s in('left','right'):")[0])
import sys
hand=cloud(lambda b:b[1]=='left_wrist_side'); leg=cloud(lambda b:b[1] in('left_hip_yaw','left_knee','left_hip_roll','left_hip_pitch') or b[1]=='pelvis')
for roll in(7,10,12,14,16):
  for yaw in(74,60):
    m=[]
    for ph in range(0,360,15):
        q={}
        for k,e in outs.items():
            if k in J: q[k]=eval(e.replace('^','**'),{},dict(env,ph=ph,phr=(ph+180)%360))
        for n in J: q.setdefault(n,AT[n])
        q['left_shoulder_roll']=roll; q['left_wrist_yaw']=yaw; P=fk(q); d,_=cKDTree(np.concatenate([pt(P,l,v) for l,v in leg])).query(np.concatenate([pt(P,l,v) for l,v in hand])); m.append((round(d.min(),1),ph))
    print(roll,yaw,min(m))
