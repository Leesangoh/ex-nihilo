import json,subprocess,sys,os
A='WORK/'; C=open(A+'cadpath').read().strip(); n=sys.argv[1]; L=A+'solid/t_'+n+'/'
subprocess.run(['python3','one_solid.py',n],cwd=A); T=json.load(open(A+sys.argv[2])); only=sys.argv[3:] or list(T)
for k in only:
    json.dump(T[k],open(L+k+'.test.txt','w'),ensure_ascii=False)
    for i in range(2):
        o=subprocess.run([C,'sim.stress',L,json.dumps({'tests':[k],'minutes':9})],capture_output=True,text=True).stdout
        if 'NO ANSWER' not in o: break
    print('\n'.join(l[:330] for l in o.split('\n') if l.startswith('TESTS') or 'PEAKS' in l or 'linear solve' in l),flush=True)
