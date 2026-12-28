from w_final import K,G,z0; import numpy as np
from scipy.spatial import ConvexHull
# robot frame: y flipped. rod centre line at height z (robot z, wrist at 770)
def at(z,r):
    P=[]
    for p,d in G:
        _,lo,up=K.pose(p,d); a=lo[1]*[1,-1,1]; b=up[1]*[1,-1,1]; z_=z-770
        if a[2]<z_<b[2]: P.append((a+(b-a)*(z_-a[2])/(b[2]-a[2]))[:2])
    P=np.array(P); return P
if __name__=='__main__':
    for z in(828,821.5,815,808,800,794,788,782,776,770,764):
        P=at(z,0); 
        if len(P)>3: H=P[ConvexHull(P).vertices]; print(z,len(P),'x %.1f..%.1f y %.1f..%.1f rmax %.1f'%(P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),np.hypot(*P.T).max()))
