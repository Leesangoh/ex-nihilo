import itertools,sys,collapse as c,numpy as np
from multiprocessing import Pool
P=dict(stand=(-.15,.3,-.15),squat=(-1.0,1.6,-.6)); G=['hip_pitch','knee','ankle_pitch','waist_pitch']
def job(s):
    keep=c.J; c.J=[j for j in keep if not any(g in j[0] for k,g in enumerate(G) if not s[k])]; r=[]
    for p in P.values():
        for q in(.1,-.1): r.append(c.run('short',p,T=4,push=q)['fastest_m_s'])
    c.J=keep; return s,r
if __name__=='__main__':
    with Pool(2) as p:
        for s,r in sorted(p.imap_unordered(job,itertools.product((0,1),repeat=4)),key=lambda x:max(x[1])): print([g for g,k in zip(G,s) if k],r,'worst',max(r))
