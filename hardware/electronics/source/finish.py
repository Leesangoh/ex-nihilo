"""library names into the boards, then the last check of board against schematic"""
import pcbnew,json,subprocess,collections,sys
from drive import drive; from hand import hand; from power2 import split; from place_W import dW
D={**{f'drive_{k}':drive(k) for k in('L','F','M','S','XS')},'drive_W':dW(),'hand_drive':hand(),**{d.name:d for d in split()}}
for n,d in D.items():
    f=f'final/{n}.kicad_pcb'; b=pcbnew.LoadBoard(f); fp={p['ref']:p['fp'] for p in d.parts}
    for x in b.GetFootprints():
        r=x.GetReference()
        if r in fp: l,q=fp[r].split(':'); x.SetFPID(pcbnew.LIB_ID(l,q))
    if n=='drive_XS':
        x=b.FindFootprintByReference('J2'); p=x.GetPosition(); x.SetPosition(pcbnew.VECTOR2I(p.x,p.y-20000)); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(f); subprocess.run(['kicad-cli','pcb','drc','--schematic-parity','--severity-error','--severity-warning','--format','json','-o','/tmp/d.json',f],capture_output=True); v=json.load(open('/tmp/d.json')); par=v.get('schematic_parity',[])
    nc=[x for x in par if x['type']=='net_conflict' and 'unconnected-' not in x['description']]
    print(n,'parts',len(d.parts),'nets',len(d.nets()),'errors',sum(x['severity']=='error' for x in v['violations']),'open',len(v['unconnected_items']),'warnings',dict(collections.Counter(x['type'] for x in v['violations'] if x['severity']!='error')),'parity',dict(collections.Counter(x['type'] for x in par)),'real net conflicts',len(nc),nc[:1] and nc[0]['description'])
