import os,sys; sys.argv=['x']
exec(open('WORK/cadgen/wrclash.py').read().split("if __name__")[0])
fa=M['forearm_l']; grp_=['wr_carrier','motor_w_p','motor_w_m','wr_guide','wr_ring','m_xs[1]','ball_35','wr_board','wr_sense','set_wr_w','set_wr_xs']
print('volume forearm',fa.volume(),'mass %.0f g'%(fa.volume()*2.81e-3))
for n in M:
    v=M[n].volume(); print(n,round(v),'mm3 | al %.1f st %.1f ti %.1f'%(v*2.81e-3,v*7.85e-3,v*4.43e-3)) if n.startswith(('wr','ball','hand_ball','set','motor','w_s')) else 0
for dz in(0.5,5,10,20,40,60,80,100,120,150,170):
    b=[(n,round((M[n].translate([0,0,dz])^fa).volume(),1)) for n in grp_]; print(dz,[x for x in b if x[1]>.3])
