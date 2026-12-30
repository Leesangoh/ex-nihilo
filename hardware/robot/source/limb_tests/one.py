"""python one.py part tests.json : builds one part alone in limb/, reports weight, loose pieces, and runs its stress tests"""
import sys,json,subprocess,shutil,re,os
A='WORK/'; C=open(A+'cadpath').read().strip(); n=sys.argv[1]; L=A+'limb_'+n+'/'; os.makedirs(L,exist_ok=True)
for f in ('design.json','manifest.txt'): shutil.copy(A+'project/'+f,L)
shutil.copy(A+f'project/{n}.part.txt',L); [shutil.copy(A+'project/'+d,L) for d in re.findall(r'"(\w+\.part)"',open(L+n+'.part.txt').read()) for d in [d+'.txt'] if os.path.exists(A+'project/'+d)]; open(L+'main.asm.txt','w').write(f'partdown 2\nassembly "{n}" {{\n  use p = part("{n}.part")\n}}\n')
def run(call,j): return subprocess.run([C,call,L,json.dumps(j)],capture_output=True,text=True).stdout
o=run('model.export',{'file':L+'m.json','minutes':9}); print('\n'.join(l[:300] for l in o.split('\n') if ('Line' in l or 'error' in l.lower()) and 'Units' not in l))
exec(open('WORK/asm.py').read().split("IN=.25")[0]); import numpy as np
try: B=load(L+'m.json')
except Exception as e: print(o[:1500]); raise
m=list(B.values())[0]; v,i=np.unique(np.round(m.vertices,3),axis=0,return_inverse=True); t=trimesh.Trimesh(v,i.ravel()[m.faces],process=True); 
for c in sorted(t.split(only_watertight=False),key=lambda c:-abs(c.volume)): print('piece',round(c.volume),'mm3',c.bounds.round(1).tolist())
print('volume',round(t.volume)); t.export(L+'m.ply')
T=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {}
for k,d in T.items(): json.dump(d,open(L+k+'.test.txt','w'),ensure_ascii=False)
if T: print(run('sim.stress',{'tests':list(T),'minutes':9})[:200000])
