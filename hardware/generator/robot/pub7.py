import json,os,hashlib,sys
D='WORK/cad-5931/project/'; S='WORK/tmp7/saved.json'
h={f:hashlib.sha256(open(D+f,'rb').read()).hexdigest() for f in sorted(os.listdir(D)) if os.path.isfile(D+f)}
if len(sys.argv)>1 and sys.argv[1]=='done': json.dump(h,open(S,'w')); sys.exit()
old=json.load(open(S)) if os.path.exists(S) else {f:hashlib.sha256(open('WORK/cad-5931-before-mounts/project/'+f,'rb').read()).hexdigest() for f in os.listdir('WORK/cad-5931-before-mounts/project')}
ch=[f for f in h if h[f]!=old.get(f)]
print(json.dumps([{'as':'project/'+f,'path':D+f} for f in ch])); print('REMOVE',json.dumps(['project/'+f for f in old if f not in h]))
