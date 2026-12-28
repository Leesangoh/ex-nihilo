s=open('gen2.py').read()
hdr=s[:s.index("# ---------- motors")]
hdr=hdr.replace("import LEG,ARM,TOR,PEL,HEAD,NECK,FOOT,SOLE,BAND","import HEAD,FOOT").replace("from body import","from body5 import LEG,ARM,TOR,NECK,HX,SX\nfrom body import")
i=hdr.index("def shell("); j=hdr.index("def cl(")
helpers=open('help5.py').read()
hdr=hdr[:i]+helpers+hdr[j:]
h=s[s.index("HZ=[1400"):]; h=h[:h.index("# ---------- arm\n")]
h=h.replace("bore('neck_room','z','[0, -2]',51,1390,1439","bore('neck_room','z','[0, -9]',41,1390,1452")
hand=s[s.index("# ---------- hand"):]
hand=hand.replace("part('wrist_ball','손목 공',ball('knit',200,770,20.4,'천으로 감싼 손목 공')+fx('wrist',[200,0,770]),AL,G,20,MC,MCA)\n","").replace("200,770,20.6,'손목 공 자리'","200,770,19.8,'손목 공 자리'").replace("b+=fx('wrist',[200,0,770])\nFX","b+=fy('wrist_side',[200,0,770])\nFX").replace("b,AL,W,350","b,AL,W,660")
h='''
import shutil
for a,b_ in(('head_v2','head_b'),('glass_v2','head_b_glass'),('blade_v2','head_b_blade'),('camera','head_b_camera')): shutil.copy('WORK/cad-4410/project/'+a+'.part.txt',P+b_+'.part.txt')

LT={'body':'무릎 유닛 몸통','cover':'무릎 유닛 뒤 덮개','mid':'무릎 유닛 가운데 판','front':'무릎 유닛 앞통','carrier2':'무릎 유닛 출력판','trim':'무릎 유닛 앞 고리'}
for n in LT:
    t=open('WORK/cad-c298/project/'+n+'.part.txt').read().split(chr(10))
    k=min(i for i,l in enumerate(t) if l.strip().startswith('frame '))
    if n in('body','front','mid','cover'): t.insert(k,'  // why: 허벅지에 들어가도록 고정 귀를 깎았습니다. 고정은 앞통 둘레 나사로 다시 정해야 합니다'+chr(10)+'  sketch slim_plan on xy(-20) { outline = circle(r: '+('61.2' if n=='cover' else '61.6')+') }'+chr(10)+'  slim = cut(slim_plan, outside: true)')
    open(P+'l_'+n+'.part.txt','w').write(chr(10).join(t))
'''
hand='''
# ---------- hand: outer pieces of the hand design
'''+open('hand5.py').read()
open('gen5.py','w')  # HANDP
open('gen5.py','w').write(hdr+open('parts5.py').read()+"\n# ---------- head (earlier file, waits for the face study)\nW='#F3EFE8'\n"+h+hand)
