"""python temporal.py IN_DIR OUT_DIR SHOT [N]: follows every surface over 2N+1 pictures and averages it, so that grain that changes from picture to picture goes away"""
import cv2,sys,os,glob,numpy as np
cv2.setNumThreads(2)
def load(d,s): return {int(p.rsplit('_',1)[1][:4]):p for p in sorted(glob.glob(f'{d}/{s}_*.*'))}
MASK=None
def rob(k,sh):
    '''1 where a robot (or what it holds) is, a little wider than its outline'''
    m=cv2.imread(MASK%k,0); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); m=cv2.resize(m,(sh[1],sh[0])); return cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255
def filt(P,k,N=3,sig=9.):
    A=cv2.imread(P[k]); h,w=A.shape[:2]; g=cv2.GaussianBlur(cv2.cvtColor(A,cv2.COLOR_BGR2GRAY),(0,0),1.2); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); xy=np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))); num=A.astype(np.float32)*1.; den=np.ones((h,w,1),np.float32); As=cv2.GaussianBlur(A,(0,0),1.5).astype(np.float32); fl=None; own=None if MASK is None else 1-rob(k,(h,w))
    for sg in (1,-1):
        fl=None
        for j in range(1,N+1):
            if k+sg*j not in P: break
            B=cv2.imread(P[k+sg*j]); gb=cv2.GaussianBlur(cv2.cvtColor(B,cv2.COLOR_BGR2GRAY),(0,0),1.2); fl=D.calc(g,gb,None if fl is None else fl*(j/(j-1))); m=xy+fl; W=cv2.remap(B,m,None,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); Ws=cv2.GaussianBlur(W,(0,0),1.5).astype(np.float32); e=np.abs(Ws-As).max(2); wt=np.exp(-(e/sig)**2); wt*=((m[...,0]>=0)&(m[...,0]<w)&(m[...,1]>=0)&(m[...,1]<h)); wt=wt if own is None else wt*own*(1-cv2.remap(rob(k+sg*j,(h,w)),m,None,cv2.INTER_LINEAR)); wt=wt[...,None].astype(np.float32); num+=W*wt; den+=wt
    return np.clip(num/den+.5,0,255).astype(np.uint8)
def flick(P,Q,ks):
    """mean change of a surface from one picture to the next, film-like measure of boiling"""
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); r=[]
    for k in ks:
        a,b=Q[k],Q[k+1]; ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)]; f=D.calc(ga,gb,None); h,w=ga.shape; xy=np.dstack(np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))); W=cv2.remap(b,xy+f,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r.append(np.percentile(np.abs(W.astype(np.int16)-a).mean(2),[50,75,90]))
    return np.mean(r,0).round(2)
if __name__=='__main__':
    i,o,s=sys.argv[1:4]; N=int(sys.argv[4]) if len(sys.argv)>4 else 3; os.makedirs(o,exist_ok=True); P=load(i,s)
    if os.path.isdir(f'{i}/mask'): MASK=f'{i}/mask/{s}_%04d.png'
    for k in P:
        q=f'{o}/{s}_{k:04d}.png'
        if not os.path.exists(q): cv2.imwrite(q,filt(P,k,N))
