import json,math,os,sys
sys.path.insert(0,'WORK/cadgen')
from legdrive import K,E_,pin,force,sinth
P='WORK/cad-5931/project/'; SH=1.2      # one rod may take 60 % of the couple
def w(n,d): d.pop("notes",None); json.dump(d,open(P+n+'.test.txt','w'),ensure_ascii=False,indent=1)
def rodt(n,title,d,body,T,target,part):
    A,B=pin(d,0,'c'),pin(d,0,'a'); F=force(d,T,0)*SH; v=(d.top-d.bot,A[0]-B[0],A[1]-B[1]); L=math.sqrt(sum(x*x for x in v)); r=(11 if d is K else 9.5)
    w(n,{"title":title,"format":"3.0","target":target,"body":body,"down":[0,0,0],"clamps":[{"name":"아래 베어링","faces":[[d.bot,round(B[0],3),round(B[1],3)]]}],
      "forces":[{"name":"위 베어링","faces":[[d.top,round(A[0],3),round(A[1],3)]],"newtons":[round(F*x/L,1) for x in v],"supports":False}],"inputs":[],
      "notes":f"{T} N·m에서 연결봉 하나에 걸리는 힘 {F:.0f} N입니다. 두 봉이 토크를 60 대 40으로 나누는 경우이고, 굽힘 각도가 끝에 있을 때입니다"})
    return F
def crankt(n,title,d,body,T,target,part,xf,tc,bolt_r,sgn,dl,rc):
    A,B=pin(d,0,'c'),pin(d,1,'c'); F=force(d,T,0); v=(d.bot-d.top,pin(d,0,'a')[0]-pin(d,0,'c')[0],pin(d,0,'a')[1]-pin(d,0,'c')[1]); L=math.sqrt(sum(x*x for x in v)); u=[x/L for x in v]; zc=d.c
    FA=[F*SH*x for x in u]; FB=[-F*(2-SH)*x for x in u]
    tau=sum((q[0]-zc[0])*f[2]-(q[1]-zc[1])*f[1] for q,f in((A,FA),(B,FB)))      # about x, N mm
    rp=d.pt/2; thr=lambda q:[round(d.top,2),round(q[0],3),round(q[1],3)]; pf=lambda q:[round(d.top,2),round(q[0]+rp,3),round(q[1],3)]
    fs=[{"name":"앞쪽 봉","faces":[pf(A)],"through":thr(A),"newtons":[round(x,1) for x in FA],"supports":False},{"name":"뒤쪽 봉","faces":[pf(B)],"through":thr(B),"newtons":[round(x,1) for x in FB],"supports":False}]
    DA=(45,135,225,315) if d is K else (45,135,315)
    for k,an in enumerate(DA):
        t=math.radians(d.pa+an); y,z=bolt_r*math.sin(t),bolt_r*math.cos(t); f=-tau/len(DA)/bolt_r
        fs.append({"name":f"맞춤 핀 {k+1}","faces":[[round(xf+sgn*dl*.2,2),round(zc[0]+y,3),round(zc[1]+z,3)]],"newtons":[0,round(-z/bolt_r*f,1),round(y/bolt_r*f,1)],"supports":False})
    hole=lambda an,k:[round(xf+sgn*k,2),round(zc[0]+bolt_r*math.sin(math.radians(d.pa+an)),3),round(zc[1]+bolt_r*math.cos(math.radians(d.pa+an)),3)]
    a=math.radians(d.pa+90)
    cl=[{"name":"볼트","faces":[hole(an,tc/2) for an in(67.5,112.5,247.5,292.5)]},{"name":"모터 출력면","faces":[[xf,round(zc[0]+rc*math.sin(a),2),round(zc[1]+rc*math.cos(a),2)]],"rests":True}]
    w(n,{"title":title,"format":"3.0","target":target,"body":body,"down":[0,0,0],"clamps":cl,"forces":fs,"inputs":[]})
    return F
rodt('knee_rod_200','무릎 봉 200 N·m',K,'main.asm#knee_rod_l[0]',200,2,'knee_rod'); rodt('knee_rod_300','무릎 봉 300 N·m',K,'main.asm#knee_rod_l[0]',300,1.3,'knee_rod')
rodt('elbow_rod_60','팔꿈치 봉 60 N·m',E_,'main.asm#elbow_rod_l[0]',60,2,'elbow_rod'); rodt('elbow_rod_158','팔꿈치 봉 158 N·m',E_,'main.asm#elbow_rod_l[0]',158,1.3,'elbow_rod')
crankt('knee_crank_200','무릎 크랭크 200 N·m',K,'main.asm#knee_crank_l',200,2,'knee_crank',92-41,5.6,29,-1,3.6,26); crankt('knee_crank_300','무릎 크랭크 300 N·m',K,'main.asm#knee_crank_l',300,1.3,'knee_crank',92-41,5.6,29,-1,3.6,26)
crankt('elbow_crank_158','팔꿈치 크랭크 158 N·m',E_,'main.asm#elbow_crank_l',158,1.3,'elbow_crank',223.6,4.4,20,1,3.0,16.5)

def levert(n,title,d,body,T,target,part,holes):
    A,B=pin(d,0,'a'),pin(d,1,'a'); F=force(d,T,0); v=(d.top-d.bot,pin(d,0,'c')[0]-A[0],pin(d,0,'c')[1]-A[1]); L=math.sqrt(sum(x*x for x in v)); u=[x/L for x in v]; rp=d.pin/2; thr=lambda q:[round(d.bot,2),round(q[0],3),round(q[1],3)]; pf=lambda q:[round(d.bot,2),round(q[0]+rp,3),round(q[1],3)]
    w(n,{"title":title,"format":"3.0","target":target,"body":body,"down":[0,0,0],"clamps":[{"name":"볼트","faces":holes}],"forces":[{"name":"앞쪽 봉","faces":[pf(A)],"through":thr(A),"newtons":[round(F*SH*x,1) for x in u],"supports":False},{"name":"뒤쪽 봉","faces":[pf(B)],"through":thr(B),"newtons":[round(-F*(2-SH)*x,1) for x in u],"supports":False}],"inputs":[]})
levert('knee_lever_300','정강이 판 300 N·m',K,'main.asm#knee_lever_l',300,1.3,'knee_lever',[[92-27.5,u,v] for u,v in[(-17,418),(5,418),(-18,401),(6,401),(-17,385),(7,385)]])
levert('elbow_lever_158','팔꿈치 갈래 158 N·m',E_,'main.asm#elbow_lever_l',158,1.3,'elbow_lever',[[u,v,988.5] for u,v in((224,16),(224,-16),(176,16),(176,-16),(189.5,27.2),(203.5,27.8))])
