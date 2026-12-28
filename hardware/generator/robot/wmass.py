import json,re
DEN={'7075-T6':.00281,'304 stainless':.008,'Ti-6Al-4V':.00443}
d=json.load(open('WORK/tmpwr/wb.json')); o={}
for b in d['bodies']:
    n=b['id'].split('#')[-1]; t=open(f'WORK/cad-w/project/{n}.part.txt').read(); m=re.search(r'  mass ([\d.]+) g',t); q=re.search(r'material "([^"]+)"(?: \(density: ([\d.]+))?',t)
    rho=float(q[2]) if q[2] else DEN[q[1]]; o[n]=float(m[1]) if m else d['shapes'][b['shape']]['volume']*rho
print({k:round(v,1) for k,v in o.items()}); s=sum(o.values()); print('total',s,'without screw',s-o['w_screw'])
json.dump(dict(parts=o,total=s,motor_no_screw=round(s-o['w_screw']+1.5,1),note='1.5 g for wires, resin and glue'),open('WORK/wmotor/mass.json','w'))
