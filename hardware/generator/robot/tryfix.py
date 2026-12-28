import json,re
F='WORK/cad-5931/project/try_it.tab.txt'; d=json.load(open(F))
T=dict(hip_pitch=210,hip_roll=158,hip_yaw=48,knee=300,ankle_pitch=158,ankle_roll=48,waist_yaw=48,waist_roll=158,waist_pitch=210,neck_yaw=11,shoulder_pitch=158,shoulder_roll=158,shoulder_yaw=48,elbow=158,wrist_yaw=11,wrist_pitch=11,wrist_side=11,grip=2)
for s in d['scenes']:
    for o in s['electronics']['outputs']:
        m=o.get('motor')
        if not m: continue
        k=re.sub('^(left|right)_','',m); o['most']=f'{T[k]} N·m'
        o['to']=o['to'].replace('6.0 + 9 * walk','6.0 + 5 * walk').replace('-6.0 - 9 * walk','-6.0 - 5 * walk').replace('9.0 + 48 * grab','16.0 + 42 * grab')
for s in('left','right'): d['joints'][s+'_grip']['start']=16.0
json.dump(d,open(F,'w'),ensure_ascii=False,indent=2)
