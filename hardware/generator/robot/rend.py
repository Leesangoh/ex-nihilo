import numpy as np, numba as nb
from PIL import Image
@nb.njit(fastmath=True)
def raster(P,N,T,col,H,W,zb,nb_,cb):
    for k in range(T.shape[0]):
        a,b,c=T[k,0],T[k,1],T[k,2]
        ax,ay,az=P[a]; bx,by,bz=P[b]; cx,cy,cz=P[c]
        ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if abs(ar)<1e-9: continue
        x0=max(0,int(np.floor(min(ax,bx,cx)))); x1=min(W-1,int(np.ceil(max(ax,bx,cx))))
        y0=max(0,int(np.floor(min(ay,by,cy)))); y1=min(H-1,int(np.ceil(max(ay,by,cy))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+.5; py=y+.5
                w0=((bx-px)*(cy-py)-(by-py)*(cx-px))/ar
                w1=((cx-px)*(ay-py)-(cy-py)*(ax-px))/ar
                w2=1-w0-w1
                if w0<-1e-6 or w1<-1e-6 or w2<-1e-6: continue
                z=w0*az+w1*bz+w2*cz
                if z>zb[y,x]:
                    zb[y,x]=z
                    for i in range(3):
                        nb_[y,x,i]=w0*N[k,0,i]+w1*N[k,1,i]+w2*N[k,2,i]; cb[y,x,i]=col[k,i]
def corner_normals(V,T,ang=35):
    # weld and smooth within angle
    key=np.round(V*50).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    F=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); A=np.linalg.norm(F,axis=1,keepdims=True); f=F/np.maximum(A,1e-12)
    return _cn(inv[T].astype(np.int64),F,f,int(inv.max())+1,np.cos(np.radians(ang)))
@nb.njit
def _cn(I,F,f,nv,ca):
    n=I.shape[0]; cnt=np.zeros(nv+1,np.int64)
    for k in range(n):
        for j in range(3): cnt[I[k,j]+1]+=1
    st=np.cumsum(cnt); pos=st.copy(); lst=np.zeros(3*n,np.int64)
    for k in range(n):
        for j in range(3): lst[pos[I[k,j]]]=k; pos[I[k,j]]+=1
    N=np.zeros((n,3,3))
    for k in range(n):
        for j in range(3):
            v=I[k,j]; s=np.zeros(3)
            for q in range(st[v],st[v+1]):
                m=lst[q]
                if f[m,0]*f[k,0]+f[m,1]*f[k,1]+f[m,2]*f[k,2]>ca: s+=F[m]
            N[k,j]=s/max(np.sqrt((s**2).sum()),1e-12)
    return N
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
VIEWS={'front':(0,-1,0),'back':(0,1,0),'left':(1,0,0),'right':(-1,0,0),'iso':(-.62,-.75,.12),'isoback':(.62,.75,.15),'top':(0,-.15,1),'under':(-.5,-.7,-.5)}
def render(items,view,size=(700,1500),box=None,ss=2,flat=False):
    """items: list of (V,T,colour per face or hex). box=(centre xyz, height mm)"""
    from scipy.ndimage import gaussian_filter
    d=np.array(VIEWS.get(view,view),float); d/=np.linalg.norm(d)
    r=np.cross([0,0,1],d); r=r/np.linalg.norm(r); u=np.cross(d,r); R=np.stack([r,u,d])
    W,H=size[0]*ss,size[1]*ss
    if box is None:
        box=((0,0,800),1660)
    c=R@np.array(box[0],float); s=H/box[1]
    zb=np.full((H,W),-1e9); nn=np.zeros((H,W,3)); cb=np.zeros((H,W,3))
    for it in items:
        V,T,col=it[:3]; N=it[3] if len(it)>3 else corner_normals(V,T)
        Q=V@R.T; P=np.stack([(Q[:,0]-c[0])*s+W/2,H/2-(Q[:,1]-c[1])*s,Q[:,2]],1)
        cc=np.tile(hexc(col),(len(T),1)) if isinstance(col,str) else col
        raster(P,(N@R.T),T,cc,H,W,zb,nn,cb)
    m=zb>-1e8; bg=np.array([.93,.925,.915])
    if flat: img=np.where(m[...,None],np.array([.16,.16,.18]),bg)
    else:
        n=nn/np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9); n[...,:]*=np.sign(np.where(n[...,2:3]==0,1,n[...,2:3]))
        k=np.array([-.45,.65,.62]);k/=np.linalg.norm(k); f=np.array([.8,.15,.5]);f/=np.linalg.norm(f)
        dif=.36+.10*n[...,1]+.52*np.clip((n@k)*.75+.25,0,1)+.16*np.clip(n@f,0,1)
        h=k+np.array([0,0,1]);h/=np.linalg.norm(h); nh=np.clip(n@h,0,1)
        dark=(cb.mean(2)<.13); sp=.10*nh**28+np.where(dark,.55*nh**90+.25*np.clip(1-n[...,2],0,1)**3,0)
        z=np.where(m,zb,zb[m].min() if m.any() else 0); ao=np.ones((H,W))
        for rad,am in((4*ss,.5),(14*ss,.45)):
            g=gaussian_filter(z,rad)/1.; o=np.clip((g-z)*s/ss/ (rad/ss)/2.2,0,1); ao*=1-am*o*m
        img=np.clip(cb*(dif*ao)[...,None]*1.06+sp[...,None],0,1); img=np.where(m[...,None],img,bg)
    im=Image.fromarray((img*255).astype(np.uint8))
    return im.resize(size,Image.LANCZOS)
def sheet(items,views,path,size=(560,1200),box=None,flat=False):
    items=[(V,T,c,corner_normals(V,T)) for V,T,c in items]
    ims=[render(items,v,size,(box[i] if isinstance(box,list) else box),flat=flat) for i,v in enumerate(views)]
    o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(path)
