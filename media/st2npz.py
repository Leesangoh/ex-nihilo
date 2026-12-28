import sys,glob,os,json,numpy as np; sys.path.insert(0,'.')
from st import load
def blocks(o,path,out):
    if isinstance(o,dict):
        if '$bytes' in o: out.append((path,o['$bytes'])); return
        for k,v in o.items(): blocks(v,path+[k],out)
    elif isinstance(o,list):
        for i,v in enumerate(o): blocks(v,path+[str(i)],out)
def get(p):
    d,b=load(p); L=[]; blocks(d,[],L); b=b[1:]; s=sum(n for _,n in L); assert s==len(b),(s,len(b)); r={}; i=0
    for k,n in L: r['.'.join(k)]=b[i:i+n]; i+=n
    return d,r
if __name__=='__main__':
    p=sys.argv[1]; d,r=get(p); print({k:len(v) for k,v in r.items()}); a=d['answer']; print(a['skin']['xyz'],a['stress'],a['move'],a['skin']['tri'])
    n=len(r['answer.stress.bytes'])//2; x=np.frombuffer(r['answer.skin.xyz.bytes'],np.uint16).reshape(-1,3); print('xyz u16',x.min(0),x.max(0),x.max(0)*a['skin']['xyz']['step'],d['solid']['box']); print(np.frombuffer(r['answer.skin.xyz.bytes'],np.int16).reshape(-1,3)[:3]); s=np.frombuffer(r['answer.stress.bytes'],np.uint16); print('stress',s.max()*a['stress']['step'],a['peak']); m=np.frombuffer(r['answer.move.bytes'],np.int16).reshape(-1,3)*a['move']['step']; print('move',np.abs(m).max(0)); t=np.frombuffer(r['answer.skin.tri.bytes'],np.uint32); print('tri',t.min(),t.max(),n)
