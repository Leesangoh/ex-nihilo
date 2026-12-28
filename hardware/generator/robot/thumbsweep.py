from handfk import *
d=json.load(open('WORK/tmp5931/zero.json')); M0=np.array([b['matrix'] for b in d['bodies'] if b['id'].endswith('chassis_l')][0],float).reshape(4,4).T
names=[n for v in LK.values() for n in v]; o=bodies(names,'WORK/tmp5931/zero.json')
RR={'index':.9,'middle':1,'ring':1.08,'little':1.15}
def Q(g,turn,lift,tb,te):
    q={}
    for f,r in RR.items(): q[f+'_bend']=g*(r if f!='index' else 1); q[f+'_curl']=g*r*1.08; q[f+'_end']=g*r*.65
    q.update(thumb_turn=turn,thumb_lift=lift,thumb_bend=g*tb,thumb_end=g*te); return q
T0=fk(Q(16,44,64,.6,.7)); iM=np.linalg.inv(M0)
ap=lambda T,P:P@T[:3,:3].T+T[:3,3]
PT={}
for l,ns in LK.items():
    for n in ns:
        P,_=trimesh.sample.sample_surface(o[n],1600 if 'palm' not in l else 5000,seed=1); PT.setdefault(l,[]).append(ap(np.linalg.inv(T0[l]),ap(iM,P)))
PT={k:np.concatenate(v) for k,v in PT.items()}
if __name__=='__main__':
    th=['thumb_proximal','thumb_middle','thumb_distal']; fi=[l for l in LK if l.split('_')[0] in RR]
    gs=[0,8,16,24,32,40,48,56,64,74]
    F={g:cKDTree(np.concatenate([ap(fk(Q(g,0,0,.6,.7))[l],PT[l]) for l in fi+['palm']])) for g in gs}
    res=[]
    for turn in (40,48,56,64,72,80):
        for lift in(36,44,52,58,64,70):
            for tb,te in((.6,.7),(.35,.35),(.15,.15)):
                row=[]
                for g in gs:
                    T=fk(Q(g,turn,lift,tb,te)); P=np.concatenate([ap(T[l],PT[l]) for l in th[1:]]); row.append(F[g].query(P)[0].min())
                T=fk(Q(16,turn,lift,tb,te)); P=np.concatenate([ap(T[l],PT[l]) for l in th]); res.append((min(row),turn,lift,tb,round(-P[:,1].min(),1),[round(x,1) for x in row]))
    for r in sorted(res,key=lambda r:-r[0])[:25]: print(r)
    print('palm depth',-PT['palm'][:,1].min())
    for r in res:
        if r[1:4] in((44,64,.6),(48,64,.6),(56,64,.6),(48,58,.6)): print(r)
