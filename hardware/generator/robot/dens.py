import re,glob
# the saved page writes densities in g/mm3; keep the same form
for f in glob.glob('WORK/cad-5931/project/*.part.txt'):
    s=open(f).read(); t=re.sub(r'density: ([\d.]+) kg/m3',lambda m:'density: %.10g g/mm3'%(float(m[1])/1e6),s)
    if t!=s: open(f,'w').write(t)
# knee unit: six drawn shells stand for the whole 2.8 kg unit; hand frame carries the motors, board and cables that are not drawn (hand 0.96 kg)
P='WORK/cad-5931/project/'
for n,m in dict(l_body=650,l_mid=900,l_front=700,l_cover=120,l_carrier2=400,l_trim=30).items():
    s=open(P+n+'.part.txt').read(); s=re.sub(r'\n  mass [^\n]*','',s); s=re.sub(r'(\n  color [^\n]*)',r'\1\n  mass %d g'%m,s,count=1); assert 'mass' in s; open(P+n+'.part.txt','w').write(s)
s=open(P+'hand_chassis.part.txt').read(); open(P+'hand_chassis.part.txt','w').write(s.replace('mass 575 g','mass 605 g'))
# material and making chosen by the person on the page: keep their header lines
for n in('shin_plate','thigh_plate'):
    k=open('WORK/cadgen/keep/'+n+'.txt').read().split('\n'); m=open(P+n+'.part.txt').read().split('\n')
    f=lambda L:next(i for i,l in enumerate(L) if l.strip().startswith('//'))
    open(P+n+'.part.txt','w').write('\n'.join(k[:f(k)]+m[f(m):]))

# steel drive parts weigh what they are drawn as
for n in('knee_crank','knee_lever','knee_rod','knee_axle','elbow_crank','elbow_lever','elbow_rod','elbow_axle'):
    s=open(P+n+'.part.txt').read(); open(P+n+'.part.txt','w').write(re.sub(r'\n  mass [^\n]*','',s))
