"""hollow a limb part: inner copy of the outer skin is cut out, then bosses go back in and are trimmed to the outer skin"""
import re, numpy as np
P='WORK/project/'
def hollow(part, wall, z0, z1, bosses):
    t=open(P+part+'.part.txt').read()
    if '  // hollow' in t: a=t.index('  // hollow'); b=t.index('  // end of hollow\n')+len('  // end of hollow\n'); t=t[:a]+t[b:]
    V={k:eval(re.search(rf'  let core_{k} = (\[[^\]]*\])',t)[1]) for k in 'swfbqx'}
    s=np.array(V['s'],float); o=np.argsort(s); zs=[z1]+[z for z in V['s'] if z0+8<z<z1-8]+[z0]
    line=re.search(r'  let core_curves = [^\n]*\n',t)[0]; skin=re.search(r'core_w\[i\] - ([\d.]+)',line)[1]; w=float(skin)+wall
    L='  // hollow\n  // why: Only %.1f mm under the outside is left, the rest is hollow. Motor and axle seats are filled again\n'%wall
    for k in 'swfbqx': L+=f'  let in_{k} = [{", ".join(f"{(z if k=="s" else np.interp(z,s[o],np.array(V[k],float)[o])):.3f}" for z in zs)}]\n'
    c=line.replace('core_curves','in_curves'); c=re.sub(r'core_([swfbqx])\[',r'in_\1[',c).replace('- '+skin+')',f'- {w:.2f})'); c=re.sub(r'to: 13, count: 14|to: 15, count: 16|plot\(i, from: 0, to: \d+, count: \d+',lambda m:f'plot(i, from: 0, to: {len(zs)-1}, count: {len(zs)}' if m[0].startswith('plot') else m[0],c,1)
    L+=c+'  inside = cut(sew: [in_curves])\n'
    for n,plane,outline,h in bosses: L+=f'  sketch {n}_plan on {plane} {{ outline = {outline} }}\n  {n} = extrude({n}_plan, {h})\n'
    L+='  trim = cut(sew: [core_curves], outside: true)\n  // end of hollow\n'
    t=t.replace('  core = sew([core_curves])\n','  core = sew([core_curves])\n'+L,1); t=re.sub(r'\n  mass [\d.]+ g\n','\n',t); open(P+part+'.part.txt','w').write(t)
def scalm(part):
    t=open(P+part+'.part.txt').read(); t=re.sub(r'  material "7075-T6"\n','  material "Scalmalloy" (density: 0.00267 g/mm3, modulus: 70000 MPa, yield: 450 MPa)\n',t,1); t=re.sub(r'  made by machine\n(  or made by[^\n]*\n)?','  // why: a hollow shape cannot be milled. It is built up from molten metal powder, and only the faces for bearings and motors are machined afterwards\n  made by print(process: "DMLS")\n',t,1); open(P+part+'.part.txt','w').write(t)
