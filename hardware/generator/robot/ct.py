t=open('WORK/cadgen/mktests.py').read()
i=t.index("def crankt("); j=t.index("rodt('knee_rod_200'")
t=t[:i]+r'''def crankt(n,title,d,body,T,target,part,xf,tc,bolt_r,sgn,dl,rc):
    A,B=pin(d,0,'c'),pin(d,1,'c'); F=force(d,T,0); v=(d.bot-d.top,pin(d,0,'a')[0]-pin(d,0,'c')[0],pin(d,0,'a')[1]-pin(d,0,'c')[1]); L=math.sqrt(sum(x*x for x in v)); u=[x/L for x in v]; zc=d.c
    FA=[F*SH*x for x in u]; FB=[-F*(2-SH)*x for x in u]
    tau=sum((q[0]-zc[0])*f[2]-(q[1]-zc[1])*f[1] for q,f in((A,FA),(B,FB)))      # about x, N mm
    rp=d.pin/2; pf=lambda q:[round(d.top,2),round(q[0]+rp,3),round(q[1],3)]
    fs=[{"name":"앞쪽 봉","faces":[pf(A)],"newtons":[round(x,1) for x in FA],"supports":False},{"name":"뒤쪽 봉","faces":[pf(B)],"newtons":[round(x,1) for x in FB],"supports":False}]
    for k,an in enumerate((45,135,225,315)):
        t=math.radians(d.pa+an); y,z=bolt_r*math.sin(t),bolt_r*math.cos(t); f=-tau/4/bolt_r
        fs.append({"name":f"맞춤 핀 {k+1}","faces":[[round(xf+sgn*dl/2,2),round(zc[0]+y,3),round(zc[1]+z,3)]],"newtons":[0,round(-z/bolt_r*f,1),round(y/bolt_r*f,1)],"supports":True})
    a=math.radians(d.pa+20)
    w(n,{"title":title,"format":"3.0","target":target,"body":body,"down":[0,0,0],"clamps":[{"name":"가운데 구멍","faces":[[round(xf+sgn*tc/2,2),zc[0],zc[1]]]},{"name":"모터 출력면","faces":[[xf,round(zc[0]+rc*math.sin(a),2),round(zc[1]+rc*math.cos(a),2)]],"rests":True}],"forces":fs,"inputs":[part+".grams"]})
    return F
'''+t[j:]
k=t.index("crankt('knee_crank_200'")
t=t[:k]+"""crankt('knee_crank_200','무릎 크랭크 200 N·m',K,'main.asm#knee_crank_l',200,2,'knee_crank',92-41,5.6,29,-1,3.6,26); crankt('knee_crank_300','무릎 크랭크 300 N·m',K,'main.asm#knee_crank_l',300,1.3,'knee_crank',92-41,5.6,29,-1,3.6,26)
crankt('elbow_crank_158','팔꿈치 크랭크 158 N·m',E_,'main.asm#elbow_crank_l',158,1.3,'elbow_crank',223.6,4.4,20,1,3.0,16.5)
"""
open('WORK/cadgen/mktests.py','w').write(t)
