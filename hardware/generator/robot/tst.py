import json,sys
D='WORK/cad-5931/project/'
def P(p): return [f'{round(float(c),3)} mm' for c in p]
def F(f): return [f'{round(float(c),1)} N' for c in f]
def test(name,title,body,target,clamps,forces,inputs=()):
    """clamps: (name,[points],rests) ; forces: (name,[points],force,through)"""
    d=dict(title=title,format='5.0',target=target,body='main.asm#'+body,down=[0,0,0],inputs=list(inputs),clamps=[],forces=[])
    for n,p,rs in clamps: d['clamps'].append(dict(name=n,faces=[P(q) for q in p],**({'rests':True} if rs else {})))
    for n,p,f,th in forces: d['forces'].append(dict(name=n,faces=[P(q) for q in p],**({'force':F(f)} if len(f)==3 else {'torque':[f'{round(c,1)} N m' for c in f[3:]],**({'force':F(f[:3])} if any(f[:3]) else {})}),supports=False,**({'through':P(th)} if th is not None else {})))
    json.dump(d,open(D+name+'.test.txt','w'),ensure_ascii=False,indent=1)
