HP='WORK/cadgen/hand_src/'
HN='chassis wrist_ball wrist_frame palm_shell palm_pad web camera camera_ring root_index root_middle root_ring root_little base_shell_a base_shell_b base_shell_c mid_frame_a mid_frame_b mid_frame_c mid_shell_a mid_shell_b mid_shell_c tip_frame tip_shell tip_pad thumb_post thumb_muscle thumb_gear thumb_base thumb_mid_frame thumb_mid_shell thumb_tip_frame thumb_tip_shell thumb_tip_pad'.split()
X180={'knuckle_l':[('tip','tip_m')],'knuckle_r':[('tip','tip_m')],'thumb_mid_frame':[('tip','tip_m')],'thumb_base':[('tip','tip_m')]}
for n in HN:
    t=open(HP+n+'.part.txt').read().rstrip()
    assert t.endswith('}')
    add=''
    if n=='chassis':
        add="  // 손목 옆굽힘 축과 이어지는 기준\n  frame wrist_side = place(origin: [0, 0, 0], z: [0, 1, 0], x: [0, 0, -1])\n"
        t=re.sub(r'\n  mass [^\n]*','',t); t=t.replace('\n  color ','\n  mass 575 g\n  color ',1)
    # mirrored copies turn the other way, so the right hand uses a flipped frame
    for ln in t.split('\n'):
        q=re.match(r'\s*frame (\w+) = place\(origin: (\[[^\]]*\]), z: \[([^\]]*)\], x: (\[[^\]]*\])\)',ln)
        if q and q.group(1) in('tip','base','thumb_post','motor') or (q and n=='chassis' and q.group(1)=='thumb_post'):
            z=[-float(v) for v in q.group(3).split(',')]
            add+=f"  frame {q.group(1)}_flip = place(origin: {q.group(2)}, z: [{', '.join(f'{v:g}' for v in z)}], x: {q.group(4)})\n"
    open(P+'hand_'+n+'.part.txt','w').write(t[:-1]+add+'}\n')
