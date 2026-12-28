# which local files differ from a saved list (path sha) ; prints JSON list for publishing
import json,hashlib,glob,os,sys
P='WORK/cad-5931/project/'
live=json.load(open('WORK/tmp5931/live.json')) if os.path.exists('WORK/tmp5931/live.json') else {}
out=[]
for f in sorted(os.listdir(P)):
    h=hashlib.sha256(open(P+f,'rb').read()).hexdigest()
    if live.get(f)!=h[:len(live.get(f,h))]: out.append(f)
print(len(out)); print(json.dumps([{"as":"project/"+f,"path":P+f} for f in out]))
print('gone:',[f for f in live if not os.path.exists(P+f)])
