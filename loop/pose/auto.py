"""fits every robot of a shot that can be told apart: python auto.py SHOT base_x base_y yaw lean0 max_distance"""
from show import *
import pickle
import math
def door_(th,y,dx): t=math.radians(th); return (-.005-.7*math.sin(t)+dx,y,.115+.7*math.cos(t)+.05)
CON={('D',2,14):[c for k,th in ((0,12),(12,13),(24,18),(34,29),(42,40)) for c in ((k,'L',door_(th,-.13,-.02)),(k,'R',door_(th,-.25,-.03)))]}
def slots(s,ks,dmax,bp):
    c=C['cams'][s]; out=[]
    for r in range(0,24):
        for n in range(0,17):
            o=slot(r,n); X=torch.tensor([[[o[0]+bp[0],o[1]+bp[1],1.4]]],dtype=torch.float32).repeat(len(ks),1,1); p,z=proj(X,cam(s,ks)); p=p[:,0].numpy(); z=z[:,0].numpy(); v=(z>.5)&(p[:,0]>-100)&(p[:,0]<2020)&(p[:,1]>-200)&(p[:,1]<1000)
            if v.mean()>.45 and z[v].mean()<dmax: out.append((float(z[v].mean()),r,n))
    return sorted(out)
if __name__=='__main__':
    s,bx,by,yaw,l0,dm=sys.argv[1],*map(float,sys.argv[2:7]); det=json.load(open(f'det_{s}.json')); ks=sorted(int(k) for k in det); U=set(); R=[]; cap=cv2.VideoCapture('WORK/sync/loop.mp4')
    A={tuple(map(int,a.split(':')[0].split(','))):(tuple(map(float,a.split(':')[1].split(','))) if ':' in a else None) for a in sys.argv[7:]}; only=list(A)
    import fit as FT
    if s=='D': FT.GATE=.6
    def big(lo,hi,hmin):
        W=[]
        for k in ks:
            c=[]
            for i,d in enumerate(det[str(k)]):
                K=np.array(d['k']); mx=(K[5,0]+K[6,0])/2; h=d['box'][3]-d['box'][1]
                if lo<mx<hi and (h>hmin or d.get('man')) and K[[5,6],2].max()>.4: c.append(((d['box'][2]-d['box'][0])*h,i,K))
            if c: b=max(c,key=lambda t:t[0]); W.append(b[2]); U.add((k,b[1]))
            else: W.append(None)
        return W
    WW={} if s!='D' else {(2,14):big(300,1000,480),(2,13):big(60,290,380)}
    for z,r,n in (slots(s,ks,dm,(bx,by)) if not only else sorted((float(np.linalg.norm(np.array(C['cams'][s]['c'][0])[:2]-slot(r_,n_))),r_,n_) for r_,n_ in only)):
        x=fit(s,r,n,(A[r,n][5] if A.get((r,n)) and len(A[r,n])>5 else yaw),det,W=WW.get((r,n)),by=.3 if s=='D' else .15,sc=1.09,used=U,sh=.16,sz=.31,ls_=.2,ws=.8 if (s,r,n)==('D',2,14) else .35 if s=='D' else .2,w2=1. if s=='D' else 6.,lean0=l0,yfree=.35,anchor=(A.get((r,n)) or (0,))[:3] if A.get((r,n)) else None,con=CON.get((s,r,n),()),bp=(bx,by) if not A.get((r,n)) or len(A[r,n])<6 else A[r,n][3:5])
        if x is None: print(r,n,'-',round(z,1)); continue
        x['z']=z; print(r,n,round(z,1),'seen',x['seen'],'/',x['T'],'mm',round(x['mm']),'base',x['base'].mean(0).round(2),'lean',x['q'][::x['T']//4,1].round(2),flush=True); R.append(x)
    pickle.dump(R,open(f'fit_{s}.pkl','wb')); I=[]; T=ks[-1]
    for u in (.05,.35,.65,.95):
        k=ks[int(u*(len(ks)-1))]; cap.set(1,S[s][0]+k); f=cap.read()[1]
        for i,x in enumerate(R): draw(x,k,f,[(40,200,255),(255,120,40),(200,60,255),(60,255,255),(80,80,255),(80,255,80)][i%6]); q=x['px'][ks.index(k)]; cv2.putText(f,x['slot'],(int(q[0,0]),int(q[0,1])-60),0,1,(0,0,255),3)
        I.append(cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA))
    cv2.imwrite(f'fit_{s}.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]))
