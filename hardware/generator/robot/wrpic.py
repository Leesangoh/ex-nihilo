import sys,re; sys.path.insert(0,'WORK/cadgen'); from look import *
import trimesh
O='WORK/out/humanoid/'
def items(f,ok,cut=None,cutn=()):
    d=json.load(open(f)); it=[]
    for b in d['bodies']:
        n=b['id'].split('#')[-1]
        if not re.match(ok,n): continue
        s=d['shapes'][b['shape']]; V=B(s['positions'],'<f4').reshape(-1,3).astype(float); T=B(s['indices'],'<u4').reshape(-1,3).astype(np.int64); N=B(s['normals'],'<f4').reshape(-1,3).astype(float)
        M=np.array(b['matrix'],float).reshape(4,4).T; V=V@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T; col=hexc(b.get('color') or '#999999')
        if cut is not None and re.match(cutn,n):
            m=trimesh.Trimesh(V,T,process=True); 
            try: m=trimesh.intersections.slice_mesh_plane(m,cut[1],cut[0],cap=True,engine='manifold')
            except Exception as e:
                print('nocap',n,e); m=trimesh.intersections.slice_mesh_plane(m,cut[1],cut[0])
            fn=m.face_normals; it.append((m.vertices,m.faces.astype(np.int64),np.tile(col,(len(m.faces),1)),np.repeat(fn[:,None],3,1))); continue
        c=np.tile(col,(len(T),1))
        for q,f_ in zip(s['faces'],b.get('faces') or []):
            if f_.get('color'): c[q['first']:q['first']+q['count']]=hexc(f_['color'])
        it.append((V,T,c,N[T]))
    return it
if __name__=='__main__':
    Z='WORK/tmp5931/zero.json'
    HAND=r'(chassis|palm|web|camera|thumb|index|middle|ring|little|wrist_frame|hand)\w*_l$'
    DR=r'(forearm_l|elbow_lever_l|m_xs_l|wrist_\w+_l$|(wr_|set_wr|w_screw|motor_w|ball_35|wrist_knit)\w*(\[[01]\])?$)'
    one=lambda n:True
    def flt(ok): return '(?!.*(_r$|\\[[23]\\]))'+ok
    cam=((180,0,866),250)
    a=items(Z,flt(r'('+DR+'|'+HAND+r'|forearm_plate_l)'))
    c=items(Z,flt(r'('+DR+'|'+HAND+')'),(np.array([180,-0.01,0]),np.array([0,1.,0])),r'(forearm_l|wrist_sleeve_l|wrist_knit|wr_guide|wr_ring)')
    e=items(Z,flt(r'('+DR+'|'+HAND+')'),(np.array([180,-0.01,0]),np.array([0,1.,0])),r'(forearm_l|wrist_sleeve_l|wrist_knit|wr_guide|wr_ring|wr_carrier|motor_w)') 
    out=sys.argv[1] if len(sys.argv)>1 else O+'wrist_inside.png'
    ims=[render(x,v,(520,1000),cam,flat=False,ss=2) for x,v in((a,'iso'),(c,'front'),(e,'iso'))]
    o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(out)
