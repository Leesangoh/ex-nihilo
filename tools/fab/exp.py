"""Run in an empty working folder. Every part file on its own -> step/<set>/<part>.step ; variants of a resized part get _2, _3"""
import re,os,sys,json,subprocess,shutil,collections
from concurrent.futures import ThreadPoolExecutor
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../hardware/'); C=os.environ['CADPATH']      # the command line tool of 3D Builds. It comes with a design
SETS={'robot':(H+'robot/source/',['main.asm.txt']),'motor_L':(H+'motor_L/source/',['main.asm.txt']),'motor_F':(H+'joint_motors/source/',['f_motor.asm.txt']),'motor_M':(H+'joint_motors/source/',['m_motor.asm.txt']),'motor_S':(H+'joint_motors/source/',['s_motor.asm.txt']),'motor_XS':(H+'joint_motors/source/',['x_motor.asm.txt']),'motor_W':(H+'wrist_motor_W/source/',['main.asm.txt']),'hand':(H+'hand/source/',['main.asm.txt']),'finger_motor':(H+'hand_motors/source/',['finger.asm.txt']),'palm_motor':(H+'hand_motors/source/',['palm.asm.txt'])}
def jobs():
    J=[]
    for s,(d,A) in SETS.items():
        seen=collections.OrderedDict()
        for a in A:
            for m in re.finditer(r'^\s*use (\w+) = part\("(\w+)\.part"([^\n]*)\)',open(d+a).read(),re.M):
                arg=re.sub(r',\s*(copies|mirror): [^,)]*','',m[3]).strip(); seen.setdefault(m[2],collections.OrderedDict()).setdefault(arg,[]).append(m[1])
        for p,V in seen.items():
            for i,(arg,ids) in enumerate(V.items()): J.append((s,d,p,p+('' if i==0 else f'_{i+1}'),arg,ids))
    return J
def deps(d,p,got):
    if p in got: return
    got.add(p); [deps(d,q,got) for q in re.findall(r'"(\w+)\.part"',open(d+p+'.part.txt').read())]
def one(j):
    s,d,p,n,arg,ids=j; out=f'step/{s}/{n}.step'
    if os.path.exists(out): return
    os.makedirs(f'step/{s}',exist_ok=True); w=f'work/{s}_{n}/'; shutil.rmtree(w,ignore_errors=True); os.makedirs(w); got=set(); deps(d,p,got)
    for q in got: shutil.copy(d+q+'.part.txt',w)
    for f in('design.json','manifest.txt'): 
        if os.path.exists(d+f): shutil.copy(d+f,w)
        else: shutil.copy(H+'robot/source/'+f,w)
    open(w+'main.asm.txt','w').write(f'partdown 2\nassembly "{n}" {{\n  use p = part("{p}.part"{arg})\n}}\n')
    o=subprocess.run([C,'model.export',os.path.abspath(w),json.dumps({'file':os.path.abspath(out),'body':'p','minutes':12})],capture_output=True,text=True).stdout
    ok=os.path.exists(out); print('ok ' if ok else 'FAIL',s,n,arg,'' if ok else [l[:200] for l in o.split('\n') if 'ERR' in l][:2],flush=True)
if __name__=='__main__':
    J=jobs(); print(len(J),collections.Counter(j[0] for j in J)); json.dump([[j[0],j[2],j[3],j[4],j[5]] for j in J],open('jobs.json','w'))
    R={r['part'] for r in __import__('csv').DictReader(open(H+'robot/parts_list.csv'))}; J=[j for j in J if not(j[0]=='hand' and 'hand_'+j[2] in R)]; J.sort(key=lambda j:(j[0]!='motor_L',j[0]=='robot')); print(len(J))
    with ThreadPoolExecutor(3) as ex: list(ex.map(one,J))
    print('END')
