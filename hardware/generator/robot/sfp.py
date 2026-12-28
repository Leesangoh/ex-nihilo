import json,hashlib,os,sys
D='WORK/cad-5931/project/'; S='WORK/tmp7/sf_saved.json'; B='WORK/cad-5931-before-safety/project/'
H=lambda d:{f:hashlib.sha256(open(d+f,'rb').read()).hexdigest() for f in sorted(os.listdir(d))}
if sys.argv[1:]==['done']: json.dump(H(D),open(S,'w')); sys.exit()
o=json.load(open(S)) if os.path.exists(S) else H(B); h=H(D)
print(json.dumps([{'as':'project/'+f,'path':D+f} for f in h if h[f]!=o.get(f)])); print('REMOVE',json.dumps(['project/'+f for f in o if f not in h]))
