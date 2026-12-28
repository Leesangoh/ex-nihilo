from tele import *
RS['C']=rec('C','f3600/0'); G=G0_
D0=[((-1,0,0,0),(1620,677)),((-1,0,1,0),(1778,652))]
for L in (C240,):
    L[:]=[x for x in L if x[0]!=(0,1,1,0)]
Gp[:]=[x for x in Gp if x[0] not in((0,2,1,0),)]
def sim(s,OB,p0,fprior,k1=0.):       # one similarity from the recovered path to the hall, plus the lens
    def F(p,full=0):
        e=[P2(L,G,*cams(s,p,i),p[8])-np.array([u for _,u in L]) for i,L in OB]
        return e if full else np.r_[np.concatenate(e).ravel(),(p[7]-fprior[0])/fprior[1],p[8]*40]
    q=least_squares(F,np.r_[p0,k1],loss='soft_l1',f_scale=3,x_scale=[.05,.05,.05,.05,1,1,1,60,.02],max_nfev=600); p=q.x
    print(s,'cost %.0f f %.0f k1 %.3f'%(q.cost,p[7],p[8]),[np.linalg.norm(x,axis=1).round(1).tolist() for x in F(p,1)]); c=cams(s,p,slice(None))
    c=[cams(s,p,i)[1] for i in range(len(RS[s]['C']))]; print('  path',np.round(c[::max(1,len(c)//6)],2).tolist()); return p
def start(s,a,ia,b,ib,f):     # a,b: (rotvec,c) at two frames
    R=RS[s]['R']; C=RS[s]['C']; Q=Ro.from_rotvec(a[:3]).as_matrix().T@R[ia]; Rm=R[len(R)//2]; S=Rm.T@np.diag([1,1,f/RS[s]['f0']])@Rm; sc=np.linalg.norm(b-a[3:6])/np.linalg.norm(S@(C[ib]-C[ia])); return np.r_[np.log(sc),Ro.from_matrix(Q).as_rotvec(),a[3:6]-sc*Q@S@(C[ia]-C[0]),f]
if __name__=='__main__':
    out={}
    j=np.load('joint.npy')
    out['E']=sim('E',[(0,E0),(-1,shift(EL,18,0))],j[:8],(1080,60)); out['A']=sim('A',[(0,A0),(-1,shift(AL,4,0))],j[8:16],(1400,80))
    from solve3 import init
    a=init('D',D9,-1,.7,.3,[-4.3,-.3,2.],1232.); out['D']=sim('D',[(0,D0),(-1,D9)],start('D',a,-1,a[3:6]+np.array([.0,-.3,-1.6]),0,1232.),(1232,20))
    i240=RS['C']['n'].index(240); g=pnp('C240',[C240],0.,.05,[[0,-3,1.4]],[4500]); a=np.r_[g[:3],g[4:7]]
    for f in (3600.,4500.): out['C']=sim('C',[(0,C0),(i240,C240)],start('C',a,i240,a[3:6]+np.array([-1.,3.5,.1]),0,f),(f,1500))
    pnp('G',[Gp],0,.05,[[0,-1.5,1.4]],[4500]); np.save('sims.npy',out,allow_pickle=True)
