import pcbnew,subprocess,sys,os
def route(n,mp=30,t=1500):
    b=pcbnew.LoadBoard(n+'.kicad_pcb'); pcbnew.ExportSpecctraDSN(b,n+'.dsn'); s=open(n+'.dsn').read()
    s=s.replace('(rule','(control (via_at_smd on))\n    (rule',1) if 'via_at_smd' not in s else s
    open(n+'.dsn','w').write(s)
    if os.path.exists(n+'.ses'): os.remove(n+'.ses')
    r=subprocess.run(['xvfb-run','-a','java','-Xmx3g','-jar','../freerouting.jar','-de',n+'.dsn','-do',n+'.ses','-mp',str(mp),'-mt','1','-dct','0'],capture_output=True,text=True,timeout=t); print((r.stdout+r.stderr)[-900:])
    print(pcbnew.ImportSpecctraSES(b,n+'.ses')); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(n+'_r.kicad_pcb')
if __name__=='__main__': route(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 30)
