"""sec.py: plan. draws a cut through posed bodies. sec(plane axis, value, regex, pose, box, file)"""
from fk7 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def sec(cases,rx,out,cols=3,size=7):
    rows=(len(cases)+cols-1)//cols; fig,ax=plt.subplots(rows,cols,figsize=(size*cols,size*rows),squeeze=False); cm=plt.get_cmap('tab20')
    ns=names(rx); 
    for a in ax.flat: a.axis('off')
    for a,(ttl,axis,val,q,bx) in zip(ax.flat,cases):
        a.axis('on'); T=pose(q); o=np.zeros(3); o[axis]=val; nn=np.zeros(3); nn[axis]=1; k=[i for i in range(3) if i!=axis]; used=0
        for i,n in enumerate(ns):
            b=B[n]; R,t=T[n]; V=b[2]@R.T+t
            if V[:,axis].min()>val or V[:,axis].max()<val: continue
            L=trimesh.intersections.mesh_plane(trimesh.Trimesh(V,b[3],process=False),nn,o)
            if not len(L): continue
            if L[:,:,k[0]].max()<bx[0] or L[:,:,k[0]].min()>bx[1] or L[:,:,k[1]].max()<bx[2] or L[:,:,k[1]].min()>bx[3]: continue
            from matplotlib.collections import LineCollection
            c=cm(used%20); used+=1
            a.add_collection(LineCollection(L[:,:,k],colors=[c],linewidths=1.3)); 
            inb=L.reshape(-1,3); inb=inb[(inb[:,k[0]]>bx[0])&(inb[:,k[0]]<bx[1])&(inb[:,k[1]]>bx[2])&(inb[:,k[1]]<bx[3])]
            if len(inb): a.text(*inb[len(inb)//2][k],n,fontsize=7,color=c)
        a.set_xlim(bx[0],bx[1]); a.set_ylim(bx[2],bx[3]); a.set_aspect('equal'); a.set_title(ttl); a.grid(alpha=.25)
    plt.tight_layout(); plt.savefig(out,dpi=65); plt.close()
