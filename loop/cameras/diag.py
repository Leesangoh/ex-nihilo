import sys,json,pickle,numpy as np,cv2
sys.path.insert(0,'WORK/pose')
import fit as FT
from fit import *
FR=24000/1001
def ours(npz,slot_,i=None):
    A=np.load(npz); M=json.loads(str(A['meta'])); i=[k for k,m in enumerate(M) if m['slot']==slot_][0] if i is None else i; X=A[f'x{i}'][1:].astype(float).copy(); L=M[i]['links']
    if M[i]['mirror']: X[...,1]*=-1
    r,n=map(int,slot_.split(',')); X[...,:2]+=slot(r,n); return X,L
def rep(shot,npz,slot_):
    X,L=ours(npz,slot_); R=[r for r in pickle.load(open(f'WORK/pose/fit_{shot}.pkl','rb')) if r['slot']==slot_][0]; ks=R['ks']; J=dict(ls=('left_shoulder_pitch',5),rs=('right_shoulder_pitch',6),le=('left_elbow',7),re=('right_elbow',8),lw=('left_wrist_side',9),rw=('right_wrist_side',10)); out={}
    for a,(l,j) in J.items():
        P=np.stack([X[k,L.index(l),:3] for k in ks]); p,z=proj(torch.tensor(P[:,None],dtype=torch.float32),cam(shot,ks)); out[a]=(p[:,0].numpy(),R['px'][:,j],R['K'][:,j])
    return ks,out
if __name__=='__main__':
    for shot,npz,s in (('D','WORK/sync/v4/actors_D.npz','2,14'),('D','WORK/sync/v4/film_D.npz','2,13'),('G','WORK/sync/v4/actors_G.npz','18,12'),('G','WORK/sync/v4/film_G.npz','18,11'),('F','WORK/sync/v4/actors_F.npz','5,8'),('F','WORK/sync/v4/film_F.npz','6,8')):
        ks,o=rep(shot,npz,s); w=np.linalg.norm(o['ls'][1]-o['rs'][1],axis=1).max(); print(shot,s)
        for a,(p,f,K) in o.items():
            v=K[:,2]>.5; d=p-f; c=[np.corrcoef(np.gradient(p[:,i]),np.gradient(f[:,i]))[0,1] for i in (0,1)]; sp=lambda q:np.abs(np.gradient(q,axis=0)).sum()
            print('  ',a,'offset/shoulder',np.round(np.median(d,0)/w,2),'moving diff',np.round(np.std(d,0)/w,2),'velocity corr',np.round(c,2),'path ours/fit',round(sp(p)/sp(f),2),'| raw film path/fit',round(sp(K[v][:,:2])/max(sp(f[v]),1),2) if v.sum()>5 else '')
