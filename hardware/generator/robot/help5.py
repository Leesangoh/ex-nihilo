def tslist(n,cr):
    t=[round(x,2) for x in np.linspace(0,360,n)]
    for c in cr:
        k=min(range(len(t)),key=lambda q:abs(t[q]-c)); t[k]=c; t.insert(k,c)
    return t
def curves(L,rows,d,axis='z',n=33,crease=(),ridge=0.0,wd=55):
    """sections (s,cx,cy,w,f,b,q); d offsets, crease = angles that get a sharp long edge"""
    m=len(rows); g=lambda v:f'{round(v,2):g}'; col=lambda k,e=0:'['+', '.join(g(r[k]+e) for r in rows)+']'
    ts=tslist(n,crease); s=f"  let {L}s = {col(0)}\n  let {L}w = {col(3)}\n  let {L}f = {col(4)}\n  let {L}b = {col(5)}\n  let {L}q = {col(6)}\n  let {L}t = [{', '.join(g(t) for t in ts)}]\n"
    gr=f" + {d}" if d>0 else (f" - {-d}" if d<0 else "")
    cx=g(rows[0][1]); cy='' if not any(r[2] for r in rows) else f"{L}y[i] + "
    if len(set(r[1] for r in rows))>1: s+=f"  let {L}x = {col(1)}\n"; cx=f"{L}x[i]"
    if cy: s+=f"  let {L}y = {col(2)}\n"
    k=''
    if crease and ridge:
        tent=[max([0]+[1-min(abs(t-c),360-abs(t-c))/wd for c in crease]) for t in ts]
        s+=f"  let {L}k = [{', '.join(f'{1+ridge*v:.4g}' for v in tent)}]\n"; k=f" * {L}k[j]"
    c,sn=f"cos({L}t[j] * 1 deg)",f"sin({L}t[j] * 1 deg)"
    X=f"{cx} + ({L}w[i]{gr}) * {c} * (1 + {L}q[i] * {sn} * {sn}){k}"; Y=f"{cy}(max(0, {sn}) * ({L}b[i]{gr}) + min(0, {sn}) * ({L}f[i]{gr})) * (1 + {L}q[i] * {c} * {c}){k}"
    pt=f"[{X}, {Y}, {L}s[i]]" if axis=='z' else f"[{X}, {L}s[i], {Y}]"
    return s+f"  let {L}curves = plot(i, from: 0, to: {m-1}, count: {m}, at: plot(j, from: 0, to: {len(ts)-1}, count: {len(ts)}, at: {pt}))\n"
def shell(name,rows,d=0,axis='z',n=33,cm=None,crease=(),ridge=0.0):
    return f"  // {cm or '단면을 차례로 이은 겉면'}\n"+curves(name+'_',rows,d,axis,n,crease,ridge)+f"  {name} = sew([{name}_curves])\n"
def hollow(name,rows,d,n=33,crease=(),ridge=0.0,cm='안쪽을 비워 얇은 판으로 만듭니다'):
    return f"  // {cm}\n"+curves(name+'_',rows,d,'z',n,crease,ridge)+f"  {name} = cut(sew: [{name}_curves])\n"
def keep(name,axis,path,cm=None):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]
    return cl(cm)+f"  sketch {name}_plan on {pl} {{ outline = path({path}) }}\n  {name} = cut({name}_plan, outside: true)\n"
