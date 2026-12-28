"""body motion of one robot of the film, read from its joints in the picture: python fit.py SHOT r,n [yaw0]
Unknowns every 6 pictures: height, lean, waist turn, neck turn, nod, 2 arms; one stand (x, y, turn, slow drift) for the shot. The film's robot is SC times ours; angles carry over."""
import json,sys,numpy as np,torch,cv2,math
C=json.load(open('WORK/sync/cams_all.json')); O=C['obj']; PX,PY=O['PX'],O['PY']; torch.set_num_threads(1); torch.manual_seed(0); SC=1.09; DZ=.02
slot=lambda r,n:np.array([r*PX+.02,-n*PY+.77]); S=json.load(open('WORK/sync/shots.json'))
LO=torch.tensor([.50,-.05,-1.25,-1.2,-.7]+[-2.6,.06,-1.4,-2.05,-1.5,-1.,-.6]+[-2.6,-1.6,-1.4,-2.05,-1.5,-1.,-.6]); HI=torch.tensor([.785,1.05,1.25,1.2,.9]+[1.0,1.6,1.4,-.03,1.5,1.,.6]+[1.0,-.06,1.4,-.03,1.5,1.,.6])
P0=torch.tensor([.77,.1,0,0,.1]+[-.3,.25,0,-.8,0,0,0]+[-.3,-.25,0,-.8,0,0,0]); SG=torch.tensor([.05,.3,.22,.4,.3]+[.7,.25,.5,.7,.7,.4,.3]*2)
def rot(a,ax):
    c,s,o,z=torch.cos(a),torch.sin(a),torch.ones_like(a),torch.zeros_like(a); M={0:[o,z,z,z,c,-s,z,s,c],1:[c,z,s,z,o,z,-s,z,c],2:[c,-s,z,s,c,z,z,z,o]}[ax]; return torch.stack(M,-1).reshape(*a.shape,3,3)
SH=.18; SZ=.298
V=lambda *v:torch.tensor(v,dtype=torch.float32)
def pts(q,base):
    """17 COCO points and the two hands' grip points of our robot, in kitchen coordinates; q (T,19), base (T,3)"""
    h,l,w,ny,nd=q[:,0],q[:,1],q[:,2],q[:,3],q[:,4]; back=-.014-.115*(.775-h)-.172*l+.013*l**2; B=rot(base[:,2],2); z=torch.zeros_like(h); loc=lambda R,v:(R@v)
    pel=torch.stack([back,z,h],-1); W0=rot(l/2,1); t=pel+W0@V(0,0,.162); T=rot(w,2)@rot(l,1); hipR=W0; out={}
    out[11]=pel+hipR@V(0,.092,0); out[12]=pel+hipR@V(0,-.092,0); neck=t+T@V(0,0,.388); H=T@rot(ny,2)@rot(nd,1); out[0]=neck+H@V(.09,0,.095); out[1]=neck+H@V(.075,.035,.13); out[2]=neck+H@V(.075,-.035,.13); out[3]=neck+H@V(0,.062,.12); out[4]=neck+H@V(0,-.062,.12)
    for s,k,o in ((1,5,5),(-1,6,12)):
        a=q[:,o:o+7]; p=t+T@V(0,SH*s,SZ); R=T@rot(a[:,0],1)@rot(a[:,1],0); out[k]=p; R=R@rot(a[:,2],2); p=p+R@V(0,0,-.27); out[k+2]=p; R=R@rot(a[:,3],1); p=p+R@V(0,0,-.25); out[k+4]=p; R=R@rot(a[:,4],2)@rot(a[:,5],1)@rot(a[:,6],0); out[17 if s>0 else 18]=p+R@V(0,0,-.10)
    X=torch.stack([out[i] for i in (0,1,2,3,4,5,6,7,8,9,10,11,12,17,18)],1); return (B[:,None]@X[...,None])[...,0]*SC+torch.cat([base[:,:2],z[:,None]+DZ],-1)[:,None]
def cam(s,ks):
    c=C['cams'][s]; return torch.tensor(np.array(c['R'])[ks],dtype=torch.float32),torch.tensor(np.array(c['c'])[ks],dtype=torch.float32),c['f'],c['k1']
def proj(X,cm):
    R,c,f,k1=cm; x=((X-c[:,None])@R.transpose(1,2)); z=x[...,2].clamp(min=.2); u=x[...,:2]/z[...,None]; r=(u**2).sum(-1,keepdim=True); return u*f*(1+k1*r)+V(960,540),z
def spline(T,n):
    from scipy.interpolate import make_interp_spline
    m=max(int(round((T-1)/n))+1,4); x=np.linspace(0,T-1,m); return m,np.stack([make_interp_spline(x,np.eye(m)[i],k=3)(np.arange(T)) for i in range(m)],1)
GATE=.33
def track(s,r,n,yaw,ks,det,bp=(-.55,-.1),used=None,anchor=None):
    """follows one robot through the pictures. anchor (picture, x, y): where the middle of its shoulders is in one picture; without it, its place in the hall. Between pictures the camera's own motion is taken out"""
    q=P0[None].repeat(len(ks),1); b=torch.tensor([[bp[0],bp[1],yaw]],dtype=torch.float32).repeat(len(ks),1); X=pts(q,b)+torch.tensor([*slot(r,n),0.],dtype=torch.float32); p,z=proj(X,cam(s,ks)); p=p.numpy(); f=C['cams'][s]['f']; W=[None]*len(ks); M=lambda K:[j for j in (0,3,4,5,6) if K[j,2]>.35]
    i0=0 if anchor is None else int(np.argmin(np.abs(np.array(ks)-anchor[0]))); start=None if anchor is None else np.array(anchor[1:3],float)-p[i0,[5,6]].mean(0)
    for seq in (range(i0,len(ks)),range(i0-1,-1,-1)):
        off=start if W[i0] is None or seq.step>0 else W0
        for i in seq:
            k=ks[i]; sz=f*.45/float(z[i,0]); best=None
            for di,d in enumerate(det[str(k)]):
                if used is not None and (k,di) in used: continue
                K=np.array(d['k']); sel=M(K)
                if len(sel)<2: continue
                m=K[sel,:2].mean(0); t=p[i,sel].mean(0)+(0 if off is None else off); e=np.linalg.norm(m-t)/sz
                if e<((.6 if off is None else .4) if anchor is None else (.5 if i==i0 else GATE)) and (best is None or e<best[0]): best=(e,K,m-t,di)
            if best is not None:
                off=(np.zeros(2) if off is None else off)+best[2]; W[i]=best[1]; (used.add((k,best[3])) if used is not None else None)
                if i==i0: W0=off
        if seq.step>0 and W[i0] is None: W0=start
    return W
def fit(s,r,n,yaw,det,step=6,it=1300,bp=(-.55,-.1),verbose=True,q0=None,yfree=.25,W=None,con=(),sc=None,by=.12,used=None,sh=.155,sz=.31,ls_=.3,ws=.22,lean0=.12,w2=6.,anchor=None):
    ks=sorted(int(k) for k in det); T=len(ks); W=track(s,r,n,yaw,ks,det,bp,used,anchor) if W is None else W; ok=np.array([w is not None for w in W])
    if ok.sum()<T*.25: return None
    K=np.array([w if w is not None else np.zeros((17,3)) for w in W],np.float32); inb=(K[...,0]>4)&(K[...,0]<1916)&(K[...,1]>4)&(K[...,1]<1076); wt=torch.tensor(np.clip((K[...,2]-.3)/.5,0,1)*inb)[:,:13]; tg=torch.tensor(K[:,:13,:2]); cm=cam(s,ks); o=torch.tensor([*slot(r,n),0.],dtype=torch.float32); m,Bs=spline(ks[-1]-ks[0]+1,step); Bs=torch.tensor(Bs[np.array(ks)-ks[0]],dtype=torch.float32)
    lw=torch.tensor([.7,.5,.5,1,1,1.3,1.3,1.3,1.3,1.5,1.5,.25,.25]); u=torch.zeros(m,19) if q0 is None else q0.clone(); u.requires_grad_(); b=torch.tensor([bp[0],bp[1],yaw],dtype=torch.float32); db=torch.zeros(3,requires_grad=True); dr=torch.zeros(m,3,requires_grad=True); ls=torch.zeros(1,requires_grad=True); global SC,SH,SZ; SH=sh; SZ=sz; sg=SG; pr=SG.clone(); pr[1]=ls_; pr[2]=ws; P0=torch.tensor([.77,lean0,0,0,.1]+[-.3,.25,0,-.8,0,0,0]+[-.3,-.25,0,-.8,0,0,0]); lk=torch.tensor([1.,1.,w2,1.,1.]+[1.]*14); SC=1.09 if sc is None else sc; op=torch.optim.Adam([dict(params=[u],lr=.05),dict(params=[db],lr=.015),dict(params=[dr],lr=.004)]+([dict(params=[ls],lr=.004)] if sc is None else [])); f=cm[2]
    for i in range(it):
        gm=max(.06,.4*(1-i/(it*.5)))
        for g in op.param_groups: g['lr']=g.setdefault('l0',g['lr'])*(1 if i<it*.6 else .25)
        SC=1.09*torch.exp(ls) if sc is None else sc; c=P0+u*sg; q=Bs@c; ba=b+db+Bs@dr; X=pts(q,ba); Hp=torch.cat([X[:,7:11],X[:,13:15],2*X[:,13:15]-X[:,9:11]],1); cp_=(torch.minimum(torch.minimum(.975-Hp[...,2],Hp[...,0]+.09),.90-Hp[...,1].abs()).clamp(min=0)**2).sum(1).mean()*300; X=X+o; p,z=proj(X,cm); e=(p[:,:13]-tg)*(z[:,:13,None]/f)      # metres at the robot
        d2=(e**2).sum(-1); sw=e.new_tensor(0.); rob=d2/(d2+gm**2)*gm**2; L=(rob*wt*lw).sum()/max(ok.sum(),1)*400+cp_
        a2=(u[2:]-2*u[1:-1]+u[:-2]); L=L+.15*(a2**2*lk).sum(1).mean()+.05*w2*((u[1:,2]-u[:-1,2])**2).mean()+.012*((u*sg/pr)**2).sum(1).mean()+30*((LO-c).clamp(min=0)**2+(c-HI).clamp(min=0)**2).sum(1).mean()+(db[:2]/by).pow(2).sum()*.05+(db[2]/yfree)**2*.05+((dr[1:]-dr[:-1])/.02).pow(2).sum(1).mean()*.02+(dr/.05).pow(2).sum(1).mean()*.02
        L=L+(ls/.08).pow(2).sum()*.05+sum((((X[ks.index(k_)if k_ in ks else ks.index(k_+1),13 if h_=='L' else 14]-o-torch.tensor(p_,dtype=torch.float32))/.06)**2).sum()*.02 for k_,h_,p_ in con)
        op.zero_grad(); L.backward(); op.step()
    with torch.no_grad():
        c=torch.minimum(torch.maximum(P0+u*SG,LO),HI); q=Bs@c; ba=b+db+Bs@dr; p,z=proj(pts(q,ba)+o,cm); e=((p[:,:13]-tg)*(z[:,:13,None]/f)).norm(dim=-1); w=wt>.3; med=float(e[w].median()*1000)
    SC=float(SC); return dict(sc=SC,slot=f'{r},{n}',shot=s,ks=ks,knots=c.numpy(),step=step,q=q.numpy(),base=ba.numpy(),px=p.numpy(),K=K,seen=int(ok.sum()),T=T,mm=med,per=[round(float(e[:,j][w[:,j]].median()*1000)) if w[:,j].any() else None for j in range(13)])
E=[(0,3),(0,4),(5,6),(5,7),(7,9),(6,8),(8,10),(11,12),(5,11),(6,12),(9,13),(10,14)]
def draw(R,k,im,col=(40,200,255)):
    i=R['ks'].index(k); p=R['px'][i]
    for a,b in E: cv2.line(im,tuple(int(v) for v in p[a]),tuple(int(v) for v in p[b]),col,4,cv2.LINE_AA)
    for j in range(13):
        if R['K'][i,j,2]>.4: cv2.circle(im,tuple(int(v) for v in R['K'][i,j,:2]),6,(80,255,80),-1)
if __name__=='__main__':
    import time
    s=sys.argv[1]; det=json.load(open(f'det_{s}.json')); cap=cv2.VideoCapture('WORK/sync/loop.mp4'); R=[]
    for a in sys.argv[2:]:
        r,n,y,*b_=a.split(','); t=time.time(); x=fit(s,int(r),int(n),float(y),det,**(dict(bp=(float(b_[0]),float(b_[1]))) if b_ else {})); print(a,None if x is None else (x['seen'],x['T'],round(x['mm']),x['per'],x['base'][0].round(2),x['base'][-1].round(2)),round(time.time()-t,1),flush=True); R+=[x] if x else []
    im=[]
    for k in [R[0]['ks'][int(u*(len(R[0]['ks'])-1))] for u in (.05,.35,.6,.95)]:
        cap.set(1,S[s][0]+k); f=cap.read()[1]; [draw(x,k,f,[(40,200,255),(255,120,40),(200,60,255),(60,255,255)][i%4]) for i,x in enumerate(R)]; im.append(cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA))
    cv2.imwrite('fit.jpg',np.vstack([np.hstack(im[:2]),np.hstack(im[2:])]))
