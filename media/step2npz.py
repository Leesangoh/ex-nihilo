"""python step2npz.py in.step out.npz [deflection mm]: every part of a STEP assembly in place, with name and colour"""
import sys,json,numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType,XCAFDoc_ShapeTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color,Quantity_TOC_sRGB
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
inp,out=sys.argv[1:3]; df=float(sys.argv[3]) if len(sys.argv)>3 else .12
doc=TDocStd_Document(TCollection_ExtendedString('x')); R=STEPCAFControl_Reader(); R.SetColorMode(True); R.SetNameMode(True); R.ReadFile(inp); R.Transfer(doc)
ST=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); CT=XCAFDoc_DocumentTool.ColorTool_s(doc.Main()); cache={}; O={}; M=[]
def name(l):
    a=TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else ''
def col(l,sh=None):
    c=Quantity_Color()
    for t in (XCAFDoc_ColorType.XCAFDoc_ColorSurf,XCAFDoc_ColorType.XCAFDoc_ColorGen):
        if (CT.GetColor_s(l,t,c) if sh is None else CT.GetColor(sh,t,c)): v=c.Values(Quantity_TOC_sRGB); return [round(float(x),4) for x in v]
def tess(l):
    k=l.EntryDumpToString() if hasattr(l,'EntryDumpToString') else None
    s=ST.GetShape_s(l); BRepMesh_IncrementalMesh(s,df,False,.25,True); V,F,n,fc=[],[],0,[]; e=TopExp_Explorer(s,TopAbs_FACE)
    while e.More():
        f=TopoDS.Face(e.Current()); L=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f,L)
        if t is not None:
            tr=L.Transformation(); P=[]; 
            for i in range(1,t.NbNodes()+1): p=t.Node(i).Transformed(tr); P.append((p.X(),p.Y(),p.Z()))
            r=f.Orientation()==TopAbs_REVERSED
            for i in range(1,t.NbTriangles()+1): a,b,c=t.Triangle(i).Get(); F.append((n+a-1,n+c-1,n+b-1) if r else (n+a-1,n+b-1,n+c-1))
            V+=P; n+=len(P); c=col(None,f); fc.append(c)
        e.Next()
    c=next((x for x in fc if x),None); return np.array(V,np.float32).reshape(-1,3),np.array(F,np.int32).reshape(-1,3),c
def mat(loc): t=loc.Transformation(); return np.array([[t.Value(i,j) for j in range(1,5)] for i in range(1,4)])
def comp(A,B): return np.c_[A[:,:3]@B[:,:3],A[:,:3]@B[:,3]+A[:,3]]
def walk(l,T,path,c):
    d=TDF_Label()
    if XCAFDoc_ShapeTool.IsReference_s(l): 
        XCAFDoc_ShapeTool.GetReferredShape_s(l,d); T=comp(T,mat(XCAFDoc_ShapeTool.GetLocation_s(l))); c=col(l) or c; nm=name(l) or name(d); l=d
    else: nm=name(l)
    c=col(l) or c; q=TDF_LabelSequence()
    if XCAFDoc_ShapeTool.IsAssembly_s(l) and XCAFDoc_ShapeTool.GetComponents_s(l,q):
        for i in range(1,len(q)+1): walk(q.Value(i),T,path+[nm],c)
        return
    key=l.Tag(),l.Depth(),name(l)
    if key not in cache: cache[key]=len(cache); v,f,fc=tess(l); O[f'v{cache[key]}']=v; O[f'f{cache[key]}']=f; O[f'_{cache[key]}']=fc
    i=cache[key]; M.append(dict(mesh=i,name=nm,part=name(l),path=path,color=c or O[f'_{i}'],T=T.round(6).tolist()))
q=TDF_LabelSequence(); ST.GetFreeShapes(q)
for i in range(1,len(q)+1): walk(q.Value(i),np.eye(4)[:3],[],None)
np.savez_compressed(out,meta=json.dumps(M,ensure_ascii=False),**{k:v for k,v in O.items() if k[0]!='_'}); print(out,len(M),'placed',len(cache),'meshes',sum(len(O[k]) for k in O if k[0]=='f'),'triangles')
