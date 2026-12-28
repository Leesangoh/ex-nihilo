"""turns the fixed rod joints of an assembly text into the real closed loops (piston slides, rod swings in its ball, lower eye closes on the hand)"""
import re
def frames(P,f,dlo,b,hy,hz):
    def app(n,s): P[n]=P[n].rstrip()[:-1].rstrip()+'\n'+s+'\n}\n'
    app('wr_piston.part','  frame rx = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])')
    app('wr_ball7.part','  frame rx = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n  frame ry = place(origin: [0, 0, 0], z: [0, 1, 0], x: [0, 0, 1])')
    app('wr_rod.part',f'  frame ry = place(origin: [0, 0, 0], z: [0, 1, 0], x: [0, 0, 1])\n  frame low = place(origin: [{f(dlo[0])}, {f(dlo[1])}, {f(dlo[2])}], z: [0, 0, 1], x: [0, -1, 0])')
    app('hand_wrist_ball.part',f'  frame eye_p = place(origin: [{f(b)}, {f(hy)}, {f(hz)}], z: [0, 0, -1], x: [0, 1, 0])\n  frame eye_m = place(origin: [{f(-b)}, {f(hy)}, {f(hz)}], z: [0, 0, -1], x: [0, 1, 0])')
def loops(a,S='l',k=0):
    side={'l':'left','r':'right'}[S]
    for m,s in((0,'p'),(1,'m')):
        q=2*k+m; e=s if S=='l' else {'p':'m','m':'p'}[s]      # the hub of the right hand is a mirror image
        a=re.sub(rf'joint {side}_wr_piston_{m} = fixed\((.*?), same_way: true,',rf'joint {side}_wr_piston_{m} = prismatic(\1, same_way: true, limit: -13..13, at: 0, free: true,',a)
        for n in('w_screw','wr_key','wr_pin4'): a=re.sub(rf'joint {side}_{n}_{m} = .*',f'joint {side}_{n}_{m} = fixed(wr_piston[{q}].o, {n}[{q}].o, same_way: true)',a)
        a=re.sub(rf'joint {side}_wr_ball7_{m} = .*',f'joint {side}_wr_ball7_{m} = revolute(wr_piston[{q}].rx, wr_ball7[{q}].rx, same_way: true, at: 0 deg, free: true)',a)
        r=f'wr_rod_{s}[{k}]'
        a=re.sub(rf'joint {side}_wr_rod_{m} = .*',f'joint {side}_wr_rod_{m} = revolute(wr_ball7[{q}].ry, {r}.ry, same_way: true, at: 0 deg, free: true)\n  close {side}_wr_eye_{m} = ball({r}.low, hand_ball_{S}.eye_{e}, same_way: true)',a)
    return a
