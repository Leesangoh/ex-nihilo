"""order files: gerbers, drills, positions and a parts list per board"""
import subprocess,csv,os,collections,shutil
import importlib; f=importlib.import_module('finish_defs')
O='fab'; os.makedirs(O,exist_ok=True); tot=collections.Counter(); INFO={}
QTY=dict(drive_L=2,drive_F=3,drive_M=11,drive_S=7,drive_XS=3,drive_W=4,hand_drive=2,power_switch=1,power_supply=1,**f.SENSE)
for n,d in f.D.items():
    t=f'{O}/{n}'; shutil.rmtree(t,ignore_errors=True); os.makedirs(t+'/g'); p=f'final/{n}.kicad_pcb'
    subprocess.run(['kicad-cli','pcb','export','gerbers','--subtract-soldermask','-o',t+'/g/',p],capture_output=True); subprocess.run(['kicad-cli','pcb','export','drill','-o',t+'/g/',p],capture_output=True)
    shutil.make_archive(t+'/gerbers','zip',t+'/g'); shutil.rmtree(t+'/g'); subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--units','mm','-o',t+'/positions.csv',p],capture_output=True)
    g=collections.OrderedDict()
    for q in d.parts:
        if q['fp'].startswith('exn:') and 'FUSE' not in q['fp'] or q['sym']=='TestPoint': continue
        g.setdefault((q['val'],q['mpn'],q['fp'].split(':')[1],'not fitted' if q['dnp'] else ''),[]).append(q['ref'])
    with open(t+'/parts.csv','w',newline='') as h:
        w=csv.writer(h); w.writerow(['quantity','value','maker part or requirement','footprint','note','references'])
        for (v,m,fp,nt),r in g.items(): w.writerow([len(r),v,m,fp,nt,' '.join(r)]); tot[(v,m,fp,nt)]+=len(r)*QTY[n]
with open(O+'/parts_whole_robot.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['quantity','value','maker part or requirement','footprint','note'])
    for k,c in sorted(tot.items(),key=lambda x:-x[1]): w.writerow([c,*k])
print(sum(c for k,c in tot.items() if not k[3]),'parts in the whole robot,',len(tot),'kinds')
