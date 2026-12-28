"""clash6.py group: posed clash volumes and depth between links, from zero.json. soft cloth reported apart"""
import sys; sys.path.insert(0,'WORK/cadgen'); from fk import *
import manifold3d as mf, itertools,re
SOFT=re.compile(r'knit|hip_seat|hip_fill|^neck|sole|web|pad|muscle|elbow_cap')
MM={}
def man(b):
    if b[0] in MM: return MM[b[0]]
    import trimesh
    m=trimesh.Trimesh(b[2],b[3],process=True); m.merge_vertices(); 
    x=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
    if x.volume()<0: x=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces[:,::-1],np.uint32)))
    MM[b[0]]=x; return x
def posed(b,P):
    R,t=P[b[1]]; return man(b).transform(np.c_[R,t])
def thick(v):
    # depth guess: 2*volume/area*... of the overlap
    return 0 if v.is_empty() else 2*v.volume()/max(v.surface_area(),1e-6)
def run(A,Bs,poses,base=None,min_v=20,skip=lambda a,b:False,verbose=True):
    """A,Bs: name regex. poses: dict name->q"""
    a_=[b for b in bodies if re.match(A,b[0])]; b_=[b for b in bodies if re.match(Bs,b[0])]; best={}
    for pn,q in poses.items():
        P=fk({**{n:0 for n in J},**q}); ma={b[0]:posed(b,P) for b in a_}; mb={b[0]:posed(b,P) for b in b_}
        for x in a_:
            for y in b_:
                if x[1]==y[1] or x[0]==y[0] or skip(x[0],y[0]): continue
                bx,by=ma[x[0]].bounding_box(),mb[y[0]].bounding_box()
                if any(bx[i]>by[i+3]-.05 or by[i]>bx[i+3]-.05 for i in range(3)): continue
                v=ma[x[0]]^mb[y[0]]; vol=v.volume()
                if vol>min_v:
                    k=tuple(sorted((x[0],y[0]))); best.setdefault(k,{})[pn]=(round(vol),round(thick(v),1))
    for k,d in sorted(best.items(),key=lambda kv:-max(x[0] for x in kv[1].values())):
        w=max(d,key=lambda p:d[p][0]); s='soft' if any(SOFT.search(n) for n in k) else 'HARD'
        if verbose: print(s,k,'worst',w,d[w],'poses',len(d),'zero' if any(p=='0' for p in d) else '')
    return best
W_={'0':{}}
for y in(0,75,-75):
    for r in(0,20,-20):
        for p in(-20,0,30,60):
            if (y,r,p)!=(0,0,0): W_[f'yaw{y} roll{r} pitch{p}']=dict(waist_yaw=y,waist_roll=r,waist_pitch=p)
if __name__=='__main__':
    g=sys.argv[1]
    if g=='waist': run(r'torso$|chest|abdomen|waist|m_[a-z]+\[|ring_70',r'pelvis|abdomen|waist|hip_|thigh|m_[a-z]+\[|torso$|chest|ring_70',W_)
    if g=='elbow': run(r'(forearm_l|forearm_plate_l|elbow_cap_l|elbow_lever_l|m_xs\[1\])$',r'(upper_arm_l|elbow_plate_l|elbow_knit_l|arm_top_l|arm_plate_l|torso|waist_knit)$',{str(a):dict(left_elbow=-a) for a in range(0,121,10)})
    if g=='hip':
        PS={'0':{}}
        for p in(-115,-90,-60,-30,0,25):
            for r in(-8,0,28):
                for y in(-28,0,24):
                    if (p,r,y)!=(0,0,0): PS[f'pitch{p} roll{r} yaw{y}']=dict(left_hip_pitch=p,left_hip_roll=r,left_hip_yaw=y)
        run(r'(hip_link_l|hip_seat_l|hip_cup_l|thigh_l|thigh_plate_l|m_m\[1\]|m_s\[1\]|hip_skirt_l)$',r'(pelvis|pelvis_knit|hip_knit_l|hip_fill_l|waist_knit|hip_seat_l|hip_cup_l|hip_link_l|thigh_l|thigh_plate_l|hip_skirt_l|m_f\[1\])$',PS)
