# ---- write the uses and joints that were collected
for k,(f,nm) in {'m':('set_m_fix','set_mf'),'s':('set_s_fix','set_sf'),'x':('set_x_fix','set_xf')}.items():
    L=FSETS[k]
    if L: body(nm,f,len(L))
    for i,(j,mo,lip) in enumerate(L): fixj(f'{j}_fix_bolts',f'{mo}.seat',(f'{nm}[{i}]' if len(L)>1 else nm)+'.seat',(0,0,MF[k]+lip)); 
use('  // 모터를 잡는 나사 묶음\n'+'\n'.join(USES)); join('  // 모터 고정 나사와 출력 볼트\n'+'\n'.join(JN))
for k,nm in(('m','set_mf'),('s','set_sf'),('x','set_xf')):
    if FSETS[k]: FIT.append((nm,{'m':'m_m','s':'m_s','x':'m_xs'}[k]))
FIT+=MFIT
