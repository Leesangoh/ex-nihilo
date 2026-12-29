import json,collections,subprocess,sys
f=sys.argv[1]; subprocess.run(['kicad-cli','pcb','drc','--severity-error','--format','json','-o','drc.json',f],capture_output=True); d=json.load(open('drc.json')); print(collections.Counter(v['type'] for v in d['violations']),'open',len(d['unconnected_items']))
for t in dict.fromkeys(v['type'] for v in d['violations']):
    for v in [v for v in d['violations'] if v['type']==t][:int(sys.argv[2]) if len(sys.argv)>2 else 4]: print(t,v['description'][-75:],[(i['description'][:60],round(i['pos']['x']-100,2),round(100-i['pos']['y'],2)) for i in v['items']])
