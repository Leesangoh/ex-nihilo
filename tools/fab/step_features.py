"""cylinders, cones and size of a STEP part. feats(path) -> dict"""
import os,json,numpy as np
def st(c,n): return getattr(c,n+'_s',None) or getattr(c,n)
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED,TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder,GeomAbs_Cone,GeomAbs_Plane,GeomAbs_Sphere,GeomAbs_SurfaceOfRevolution
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
def read(p):
    r=STEPControl_Reader(); assert r.ReadFile(p)==IFSelect_RetDone,p; r.TransferRoots(); return r.OneShape()
def pt(p): return np.array([p.X(),p.Y(),p.Z()])
def feats(path):
    c=path+'.json'
    if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(path): return json.load(open(c))
    s=read(path); b=Bnd_Box(); BRepBndLib.AddOptimal_s(s,b,False,False) if False else st(BRepBndLib,'Add')(s,b); b.SetGap(0.); lo,hi=b.CornerMin(),b.CornerMax(); B=[lo.X(),lo.Y(),lo.Z(),hi.X(),hi.Y(),hi.Z()]; g=GProp_GProps(); st(BRepGProp,'VolumeProperties')(s,g)
    C={}; SP={}; K=[]; PL={}; LV={}; area=0; free=0; e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=st(TopoDS,'Face')(e.Current()); a=BRepAdaptor_Surface(f); t=a.GetType(); q=GProp_GProps(); st(BRepGProp,'SurfaceProperties')(f,q); A=q.Mass(); area+=A
        if t==GeomAbs_Cylinder:
            y=a.Cylinder(); ax=y.Axis(); o,d=pt(ax.Location()),pt(ax.Direction()); r=y.Radius(); u=(a.FirstUParameter(),a.LastUParameter()); v=(a.FirstVParameter(),a.LastVParameter())
            inner=(f.Orientation()==TopAbs_REVERSED)==y.Position().Direct()
            if d[np.argmax(abs(d))]<0: d=-d; v=(-v[1],-v[0])
            o0=o-(o@d)*d; h=(o@d+v[0],o@d+v[1]); k=(tuple(np.round(o0,2)+0.),tuple(np.round(d,3)+0.),round(r,3),bool(inner))
            C.setdefault(k,[]).append((h[0],h[1],u[1]-u[0]))
        elif t==GeomAbs_Sphere:
            y=a.Sphere(); k=(*np.round(pt(y.Location()),2)+0.,round(y.Radius(),3),bool((f.Orientation()==TopAbs_REVERSED)==y.Position().Direct())); SP[k]=SP.get(k,0)+A
        elif t==GeomAbs_Cone:
            y=a.Cone(); ax=y.Axis(); K.append([pt(ax.Location()).round(3).tolist(),pt(ax.Direction()).round(4).tolist(),round(y.SemiAngle(),4),round(A,2)])
        elif t==GeomAbs_Plane:
            n=pt(a.Plane().Axis().Direction()); n=n if n[np.argmax(abs(n))]>0 else -n; k=tuple(np.round(n,3)+0.); PL[k]=PL.get(k,0)+A; q=(k,round(float(pt(a.Plane().Location())@n),2)); LV[q]=LV.get(q,0)+A
        else: free+=A
        e.Next()
    cyl=[]
    for (o,d,r,inner),L in C.items():
        L.sort(); run=[]                                                              # joins the halves of one hole, keeps steps along the axis apart
        for a,b2,w in L:
            m=next((q for q in run if a<q[1]+.02 and b2>q[0]-.02 and (abs(a-q[0])<.02 and abs(b2-q[1])<.02 or a<=q[1]+.02)),None)
            if m: m[0]=min(m[0],a); m[1]=max(m[1],b2); m[2]+=w*(b2-a)
            else: run.append([a,b2,w*(b2-a)])
        for a,b2,w in run:
            if b2-a>1e-3: cyl.append(dict(o=o,d=d,r=r,inner=inner,a=round(a,3),b=round(b2,3),turn=round(min(1.,w/(b2-a)/2/np.pi),3)))
    out=dict(box=[round(x,3) for x in B],volume=round(abs(g.Mass()),2),area=round(area,1),free=round(free/area,3),cyl=cyl,sph=[[*k,round(v,2)] for k,v in SP.items()],cone=K,planes=sorted([[*k,round(v,1)] for k,v in PL.items()],key=lambda x:-x[3])[:12],levels=sorted([[*k,h,round(v,2)] for (k,h),v in LV.items()],key=lambda x:-x[4])[:120])
    json.dump(out,open(c,'w')); return out
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]: f=feats(p); print(p,f['box'],f['volume'],'free',f['free'],len(f['cyl'])); [print('  ',c) for c in f['cyl'][:12]]
