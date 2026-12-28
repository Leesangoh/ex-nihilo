"""film | fit skeleton (orange) , simulated (blue), film keypoints green"""
import sys; sys.path[:0]=['WORK/sync','WORK/pose']
from diag import *
def sk(shot,npz,s,ks_,out,w=640):
    X,L=ours(npz,s); R=[r for r in pickle.load(open(f'WORK/pose/fit_{shot}.pkl','rb')) if r['slot']==s][0]; N=[('neck_yaw',0)]+[(f'{a}_{b}',j) for a,o in (('left',0),('right',1)) for b,j in (('shoulder_pitch',5+o),('elbow',7+o),('wrist_side',9+o))]+[('waist_pitch',12)]
    cap=cv2.VideoCapture('WORK/sync/loop.mp4'); T=[]
    for k in ks_:
        cap.set(1,S[shot][0]+k); f=cap.read()[1]; k2=min(R['ks'],key=lambda a:abs(a-k)); draw(R,k2,f)
        P=np.array([X[k,L.index(l),:3] for l,_ in N]); p,z=proj(torch.tensor(P[None],dtype=torch.float32),cam(shot,[k])); p=p[0].numpy(); q={l:p[i] for i,(l,_) in enumerate(N)}
        for a,b in [('left_shoulder_pitch','left_elbow'),('left_elbow','left_wrist_side'),('right_shoulder_pitch','right_elbow'),('right_elbow','right_wrist_side'),('left_shoulder_pitch','right_shoulder_pitch'),('neck_yaw','waist_pitch')]: cv2.line(f,tuple(int(v) for v in q[a]),tuple(int(v) for v in q[b]),(0,0,255) if 'right' in a else (255,60,0),5,cv2.LINE_AA)
        cv2.putText(f,str(k),(20,60),0,2,(0,0,255),4); T.append(cv2.resize(f,(w,w*9//16),interpolation=cv2.INTER_AREA))
    while len(T)%3: T.append(T[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
if __name__=='__main__': sk(sys.argv[1],sys.argv[2],sys.argv[3],[int(v) for v in sys.argv[4].split(',')],sys.argv[5])
