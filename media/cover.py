import sys,numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
T=len(sys.argv)>1; W,H=1600,800; F='file://WORK/node_modules/'
CSS=f'''@font-face{{font-family:A;src:url({F}@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}
@font-face{{font-family:M;src:url({F}@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative}}
.w{{position:absolute;top:96px;font:900 216px/1 A;font-stretch:125%;letter-spacing:-2px;white-space:nowrap;font-kerning:none;color:#f4f1ea;word-spacing:-14px}} .l{{right:876px}} .r{{left:866px}}
.m{{position:absolute;font:500 21px/1.5 M;color:#8b97a8}} .m b{{color:#f4f1ea;font-weight:500}} .c{{color:#ff8a3c}}'''
LAY={'back':f'<body style="background:radial-gradient(900px 620px at 50% 46%,#1b2433 0%,#0c1119 62%,#080b11 100%)"><div class="w l">EX N</div><div class="w r">HILO</div></body>',
'front':'<body></body>',
'lab':'''<body><div class=m style="left:56px;bottom:46px"><b>1.60 m</b>, 79 kg<br>62 motors, <span class=c>8 own designs</span></div><div class=m style="right:56px;bottom:46px;text-align:right"><b>Designed from the motor up</b><br>open hardware, open code, MIT</div></body>'''}
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport=dict(width=W,height=H))
    for k,h in LAY.items():
        g.set_content('x'); open('WORK/l.html','w').write(f'<!doctype html><style>{CSS}</style>'+h); g.goto('file://WORK/l.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300); g.screenshot(path=f'WORK/lay_{k}.png',omit_background=True)
    b.close()
L={k:Image.open(f'WORK/lay_{k}.png').convert('RGBA') for k in LAY}
def robot(n):
    im=Image.open(n).convert('RGBA'); im=im if im.size==(W,H) else im.resize((W,H))
    a=np.array(im).astype(float); y=np.clip((H-np.arange(H))/110,0,1)[:,None]; a[...,3]*=y; return a
A,B=(robot(x) for x in (('bf_t.png','bx_t.png') if T else ('bust_full.png','bust_xray.png')))
over=lambda bg,a: bg*(1-a[...,3:]/255)+a[...,:3]*a[...,3:]/255
bg=np.array(L['back'].convert('RGB')).astype(float); fr=np.array(L['front']).astype(float); lab=np.array(L['lab']).astype(float)
def frame(x):
    """left of x: x-ray, right of x: covers. A thin copper light runs along the seam"""
    s=np.clip((np.arange(W)-x)/3+.5,0,1)[None,:,None]; r=A*s+B*(1-s); al=(A[...,3:]*s+B[...,3:]*(1-s)); r=np.concatenate([(A[...,:3]*A[...,3:]*s+B[...,:3]*B[...,3:]*(1-s))/np.maximum(al,1e-6),al],2)
    o=over(bg,r); f=fr.copy(); f[...,3]*=(r[...,3]/255)*.8; o=over(o,f)
    d=np.abs(np.arange(W)-x)[None,:]; v=np.clip((H-np.arange(H))/140,0,1)[:,None]*np.clip(np.arange(H)/60,0,1)[:,None]; m=(r[...,3]/255)*.9+.10
    for w_,k in ((1.2,.95),(16,.30)): o+=np.exp(-(d/w_)**2)[...,None]*(v*m)[...,None]*k*np.array([255,140,60])
    return np.clip(over(o,lab),0,255).astype(np.uint8)
if T or len(sys.argv)>2: Image.fromarray(frame(800)).save('cover_t.png')
if not T:
    X0,X1=520,1080; ease=lambda u:u*u*(3-2*u); go=lambda p,q,n:[(p+(q-p)*ease((i+1)/n),60) for i in range(n)]
    seq=[(800,1300)]+go(800,X1,14); seq[-1]=(X1,1500); seq+=go(X1,X0,24); seq[-1]=(X0,1300); seq+=go(X0,800,14)[:-1]      # starts half and half, so that a still preview shows both
    fs=[Image.fromarray(frame(x)) for x,_ in seq]; fs[0].save('cover.webp',save_all=True,append_images=fs[1:],duration=[d for _,d in seq],loop=0,quality=82,method=4,kmin=0,kmax=1)
    Image.fromarray(frame(800)).save('cover_still.png')
    import os; print(os.path.getsize('cover.webp')/1e6)
