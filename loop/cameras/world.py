from joint2 import *
PX,PY,L_,W_=G; sims=np.load('sims.npy',allow_pickle=True).item(); K=.90/.914
from scipy.interpolate import UnivariateSpline
shots=json.load(open('shots.json')) if 0 else __import__('json').load(open('shots.json')); import json
def org(r,n): return np.array([r*PX,-n*PY,0])
def smooth(ns,C,R,N,s_t=2e-5,s_r=2e-7):
    t=np.arange(N); c=np.stack([UnivariateSpline(ns,C[:,k],s=len(ns)*s_t)(t) for k in range(3)],1); q=np.array([Ro.from_matrix(x@R[0].T).as_rotvec() for x in R]); q=np.stack([UnivariateSpline(ns,q[:,k],s=len(ns)*s_r)(t) for k in range(3)],1); return c,np.array([Ro.from_rotvec(a).as_matrix()@R[0] for a in q])
OUT={}
def put(s,o,c,R,f,k1=0): OUT[s]=dict(c=((c+o)*K).round(5).tolist(),R=R.round(7).tolist(),f=float(np.mean(f)),k1=k1); print(s,len(c),'f',round(float(np.mean(f))),'start',((c+o)*K)[0].round(2),'end',((c+o)*K)[-1].round(2))
# letters on the +y wall seen from A: wall plane y, letters' x and height
YW=4.62
def rays(s,o,uvs,idx,p):
    R,c,f=cams(s,p,idx); return [(c+o,R.T@np.array([(u-960)/f,(v-540)/f,1.])) for u,v in uvs]
oA=org(10,10); hit=lambda cd,y:(cd[0]+cd[1]*((y-cd[0][1])/cd[1][1]))
A_=[hit(r,YW) for r in rays('A',oA,[(925,68),(1445,68),(925,143)],0,sims['A'])]; print('letters A',np.round(A_,2).tolist())
# D: choose the bench whose view puts the letters in the same place
best=[]
for r in range(3,22):
    for n in range(2,16):
        h=[hit(x,YW) for x in rays('D',org(r,n),[(713,310),(940,315),(713,355)],-1,sims['D'])]; best.append((np.abs(np.array(h)-np.array(A_)).sum(),r,n,np.round(h,2).tolist()))
best.sort(key=lambda b:b[0]); print(best[:3]); oD=org(*best[0][1:3])
for s,o in (('A',oA),('E',org(3,6)),('D',oD)):
    N=shots[s][1]-shots[s][0]; ns=RS[s]['n']; cc=[cams(s,sims[s],i) for i in range(len(ns))]; c,R=smooth(ns,np.array([x[1] for x in cc]),np.array([x[0] for x in cc]),N); put(s,o,c,R,sims[s][7],float(sims[s][8]))
OBJ=dict(PX=PX*K,PY=PY*K,YW=YW*K,letters=(np.array(A_)*K).tolist()); 
# black wall letters from E
r=rays('E',org(3,6),[(672,420),(1272,420),(672,487),(672,510),(990,525),(305,425),(360,530)],0,sims['E']); xw=-2.8; print('black wall letters',[np.round(a+d*((xw-a[0])/d[0]),2).tolist() for a,d in r]); OBJ['loop']=[((a+d*((xw-a[0])/d[0]))*K).tolist() for a,d in r]
json.dump(dict(cams=OUT,obj=OBJ),open('cams_ade.json','w'))
# tall things: tubes, columns, racks from the recovered points
import pycolmap
def pts(s,sub,o):
    r=pycolmap.Reconstruction(f'sfm/{s}/{sub}'); P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=5 and p.error<1]); p=sims[s]; R=RS[s]['R']; Rm=R[len(R)//2]; S=Rm.T@np.diag([1,1,p[7]/RS[s]['f0']])@Rm; return np.exp(p[0])*(P-RS[s]['C'][0])@S.T@Ro.from_rotvec(p[1:4]).as_matrix().T+p[4:7]+o
Q=np.concatenate([np.c_[pts('A','k1350',oA),np.zeros((len(pts('A','k1350',oA)),1))],np.c_[pts('E','k1180',org(3,6)),np.ones((len(pts('E','k1180',org(3,6))),1))],np.c_[pts('D','k1232',oD),2*np.ones((len(pts('D','k1232',oD)),1))]]); np.save('allpts.npy',Q); print(Q.shape,np.percentile(Q,[1,50,99],axis=0).round(2))
