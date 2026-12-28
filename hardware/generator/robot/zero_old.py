import re,shutil,subprocess,os
s='WORK/cad-5931-before-safety/project'; d='WORK/tmp5931/zproj_old/project'
shutil.rmtree('WORK/tmp5931/zproj_old',ignore_errors=True); shutil.copytree(s,d)
for f in('try_it.tab.txt','design.mesh.txt','preview.mesh.txt'): os.path.exists(d+'/'+f) and os.remove(d+'/'+f)
J=['waist_yaw','waist_roll','waist_pitch','neck_yaw']+[f'{a}_{b}' for a in('left','right') for b in 'hip_pitch hip_roll hip_yaw knee ankle_pitch ankle_roll shoulder_pitch shoulder_roll shoulder_yaw elbow wrist_yaw wrist_pitch wrist_side'.split()]
t=open(d+'/main.asm.txt').read().split('\n')
for i,l in enumerate(t):
    m=re.match(r'\s*joint (\w+) = ',l)
    if m and m.group(1) in J: t[i]=re.sub(r'at: -?[\d.]+ deg','at: 0 deg',re.sub(r'limit: -?[\d.]+\.\.-?[\d.]+ deg','limit: -170..170 deg',l))
    elif m and re.search(r'follows: \w*(knee|elbow|ankle_pitch|ankle_roll|waist_pitch),',l): t[i]=re.sub(r'at: -?[\d.]+ deg','at: 0 deg',l)
open(d+'/main.asm.txt','w').write('\n'.join(t))
cad=open('WORK/cad5931.txt').read().strip()
o=subprocess.run(f'{cad} {d} --built WORK/tmp5931/zero_old.json',shell=True,capture_output=True,text=True).stdout
print([l[:300] for l in o.split('\n') if 'ERROR' in l])
print([l[:200] for l in o.split('\n') if ('WARNING' in l and 'removes nothing' not in l and 'radius of 1.5' not in l and 'tip_pad' not in l and 'Units' not in l) or 'bodies' in l][:12])
