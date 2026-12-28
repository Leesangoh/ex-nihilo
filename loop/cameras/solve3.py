from joint import *
import sys
nE,nA=(18,4); OBS=[('E',0,E0),('E',-1,shift(EL,nE,0)),('A',0,A0),('A',-1,shift(AL,nA,0)),('D',-1,D9)]
def init(s,L,idx,yaw,pit,c0,f):
    R=RS[s]['R'][idx]; G=(3.23,2.5,1.55,.713); uv=np.array([u for _,u in L],float); s1=least_squares(lambda q:(P2(L,G,Ro.from_rotvec(q[:3]).as_matrix(),q[3:6],f,0)-uv).ravel(),np.r_[look(yaw,pit).as_rotvec(),c0],loss='soft_l1',x_scale=np.r_[.1,.1,.1,1,1,1]); print(s,'pnp',s1.cost.round(1),s1.x[3:].round(2)); return s1.x
def pack():
    out=[]
    for s,L0,LL,yaw,pit,c0,f in (('E',OBS[0][2],OBS[1][2],-np.pi/2,.1,[8,0,4.5],1070.),('A',OBS[2][2],OBS[3][2],0.,.3,[-1,-7,5.],1330.),('D',D9,D9,.7,.3,[-4.3,-.3,2.],1232.)):
        i0=-1 if s=='D' else 0; a=init(s,L0,i0,yaw,pit,c0,f); R=RS[s]['R']; Q=Ro.from_rotvec(a[:3]).as_matrix().T@R[i0]; C=RS[s]['C']; Rm=R[len(R)//2]; S=Rm.T@np.diag([1,1,f/RS[s]['f0']])@Rm
        if s!='D': b=init(s,LL,-1,yaw,pit,a[3:6]+([60,0,0] if s=='E' else [15,0,0]),f); sc=np.linalg.norm(b[3:6]-a[3:6])/np.linalg.norm(S@(C[-1]-C[0]))
        else: sc=1/np.linalg.norm(C[-1]-C[0])*3
        t=a[3:6] if s!='D' else a[3:6]-sc*Q@S@(C[-1]-C[0]); out.append(np.r_[np.log(sc),Ro.from_matrix(Q).as_rotvec(),t,f])
    return np.concatenate(out+[[3.23,2.5,1.55,.713,0,0,0]])
O={'E':0,'A':8,'D':16}
def F(p,full=False):
    e=[]; G=p[24:28]; K=dict(E=p[28],A=p[29],D=p[30])
    for s,idx,L in OBS: q=P2(L,G,*cams(s,p[O[s]:O[s]+8],idx),K[s]); e.append(q-np.array([u for _,u in L]))
    if full: return e
    return np.r_[np.concatenate(e).ravel(),(p[23]-1232)/8,p[28:31]*60]
if __name__=="__main__":
    p=pack(); xs=np.r_[np.tile([.05,.05,.05,.05,1,1,1,50],3),.1,.1,.1,.05,.02,.02,.02]; s=least_squares(F,p,loss='soft_l1',f_scale=3,x_scale=xs,max_nfev=400); p=s.x
    print('cost',s.cost.round(1),'PX PY L W',p[24:28].round(3),'k1',p[28:].round(3)); 
    for (n,i,L),e in zip(OBS,F(p,True)): print(n,i,'f',p[O[n]+7].round(),'px err',np.linalg.norm(e,axis=1).round(1).tolist())
    for n in 'EAD': print(n,'path',(cams(n,p[O[n]:O[n]+8],0)[1]).round(2),(cams(n,p[O[n]:O[n]+8],-1)[1]).round(2))
    np.save('joint.npy',p)
    