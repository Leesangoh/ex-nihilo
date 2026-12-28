import json,numpy as np,sys
from fk import bodies,AT
C=np.array([[0,-1,0],[1,0,0],[0,0,1.]])
d=json.load(open('WORK/humanoid/cad_links.json')); L={l['name']:l for l in d['links']}; JN={j['child']:j for j in d['joints']}
def ax(a,t):
    a=np.array(a,float); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def fk(q,base=None):
    T={'pelvis':(np.eye(3),np.array(L['pelvis']['frame_origin_at_zero']))}
    def g(n):
        if n in T: return T[n]
        j=JN[n]; R,t=g(j['parent']); T[n]=(R@ax(j['axis'],np.radians(q.get(j['name'],0))),t+R@np.array(j['origin_in_parent'])); return T[n]
    for n in L: g(n)
    return T
if __name__=='__main__':
    g=16; q={}
    for s in('left','right'):
        for f,r in(('index',.9),('middle',1),('ring',1.08),('little',1.15)): q.update({f'{s}_{f}_bend':g*(r if f!='index' else 1),f'{s}_{f}_curl':g*r*1.08,f'{s}_{f}_end':g*r*.65})
        q.update({s+'_thumb_turn':41,s+'_thumb_lift':52,s+'_thumb_bend':g*.35,s+'_thumb_end':g*.35})
    T=fk(q)
    for s in('left','right'):
        for f in('index','little','thumb'):
            R,t=T[f'{s}_{f}_distal']; c=R@np.array(L[f'{s}_{f}_distal']['com'])+t
            b=np.concatenate([b[2] for b in bodies if b[0].startswith(f+'_tip') and b[0].endswith('_'+s[0])])@C.T/1000
            print(s,f,'json com',c.round(4),'cad box centre',((b.min(0)+b.max(0))/2).round(4))
    print('elbow sign',JN['left_elbow']['axis'],JN['left_elbow']['limits_deg'],[ (k,v) for k,v in JN['left_index_proximal'].items()][:14])
    # holds with 5 kg
    G=9.81
    def tau(q,load,joint,side='left'):
        T=fk(q); j=JN[joint]; R,t=T[joint]; a=R@np.array(j['axis']); ch=[n for n in L if joint in chain(n)]
        s=0
        for n in ch: Rn,tn=T[n]; c=Rn@np.array(L[n]['com'])+tn; s+=np.cross(c-t,[0,0,-G*L[n]['mass']])@a
        Rn,tn=T[side+'_wrist_side']; p=tn+Rn@np.array([0.03 if 0 else -0.0,0,-.09]); p=p; s+=np.cross(p-t,[0,0,-G*load])@a; return s
    def chain(n):
        o=[]
        while n!='pelvis': o.append(n); n=JN[n]['parent']
        return o
    for nm,q in dict(straight_forward=dict(left_shoulder_pitch=-90),elbow90=dict(left_elbow=-90),forearm_level_upper45=dict(left_shoulder_pitch=-45,left_elbow=-45),side=dict(left_shoulder_roll=90)).items():
        print(nm,{(j,l):round(float(tau(q,l,j)),1) for j in('left_shoulder_pitch','left_shoulder_roll','left_elbow') for l in(0,1,2.5,5)})
    print('one arm mass',sum(l['mass'] for n,l in L.items() if n.startswith('left') and not any(k in n for k in('hip','knee','ankle'))))
