import json,glob,re,numpy as np,sys; sys.path.insert(0,'.')
from st2npz import get
z=lambda b:(lambda v:(v>>1)^-(v&1))(np.ascontiguousarray(np.frombuffer(b,np.uint8).reshape(4,-1).T).view('<u4').ravel().astype(np.int64)); c=lambda b:np.cumsum(z(b).reshape(-1,3),0)
D='WORK/cad-5931/project/'; O=[]
for f in sorted(glob.glob(D+'*.test.txt')):
    n=f.split('/')[-1][:-9]; T=json.load(open(f))
    try:
        d,r=get(D+n+'.stress.txt'); a=d['answer']; x=c(r['answer.skin.xyz.bytes'])*a['skin']['xyz']['step']; s=np.cumsum(z(r['answer.stress.bytes']))*a['stress']['step']; y=float(re.search(r'yield_MPa\\?":([\d.]+)',d['key']).group(1)); B=[]
        for g in T['clamps']+T['forces']:
            for q in re.findall(r'from \[([^\]]+)\] to \[([^\]]+)\]',json.dumps(g)): B.append([[float(re.sub('[^0-9.eE+-]','',v)) for v in e.split(',')] for e in q])
        B=np.array(B); w=np.min([np.linalg.norm(np.maximum(0,np.maximum(b[0]-x,x-b[1])),axis=1) for b in B],0); O.append((n,T.get('target'),round(a['figures'][0]['value'],2),int(((s>y)&(w>2)).sum()),len(s),round(float(s[w>2].max()/y),2)))
    except Exception as e: O.append((n,T.get('target'),'?',repr(e)[:80]))
for o in O: print(*o)
json.dump(O,open('sfs.json','w'))
