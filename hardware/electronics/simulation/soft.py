import collapse as c
from multiprocessing import Pool
P=dict(stand=(-.15,.3,-.15),squat=(-1.0,1.6,-.6))
def job(k):
    keep=c.J; c.J=[(n,v,p,(d*k,tb)) for n,v,p,(d,tb) in keep]; r=[c.run('short',p,T=4,push=q)['fastest_m_s'] for p in P.values() for q in(.1,-.1,.3,-.3)]; c.J=keep; return k,r
if __name__=='__main__':
    with Pool(2) as p:
        for k,r in p.imap(job,(0,.01,.03,.06,.1,.2,.4,1)): print(k,r,'worst',max(r),'mean',round(sum(r)/len(r),2),flush=True)
