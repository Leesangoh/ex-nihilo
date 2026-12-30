"""order files: gerbers, drills, positions and a parts list per board"""
import subprocess,os,shutil
import importlib; f=importlib.import_module('finish_defs')
O='fab'; os.makedirs(O,exist_ok=True)
for n,d in f.D.items():
    t=f'{O}/{n}'; shutil.rmtree(t,ignore_errors=True); os.makedirs(t+'/g'); p=f'final/{n}.kicad_pcb'
    subprocess.run(['kicad-cli','pcb','export','gerbers','--subtract-soldermask','-o',t+'/g/',p],capture_output=True); subprocess.run(['kicad-cli','pcb','export','drill','-o',t+'/g/',p],capture_output=True)
    shutil.make_archive(t+'/gerbers','zip',t+'/g'); shutil.rmtree(t+'/g'); subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--units','mm','-o',t+'/positions.csv',p],capture_output=True)
import parts_lists; subprocess.run([__import__('sys').executable,parts_lists.__file__])      # parts lists, from the schematics
