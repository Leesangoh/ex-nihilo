import sys,json; from playwright.sync_api import sync_playwright
T=len(sys.argv)>1; W,H=1600,1500; F='file://WORK/node_modules/'; im='fx_t.png' if T else 'full_xray.png'
k=1500/800; X=lambda x:800+(x-200)*k; Y=lambda y:y*k
# side, y of label, part name points (x,y in the 400x800 frame), title, motor, peak
R=[('r',150,[(200,154)],'Neck','XS','11 Nm'),('r',330,[(282,178),(236,177)],'Shoulder','M, M','158 Nm each'),('r',455,[(286,218)],'Upper arm, turning','S','48 Nm'),('r',560,[(286,254)],'Elbow','M','158 Nm'),('r',665,[(298,327)],'Forearm, turning','XS','11 Nm'),('r',775,[(300,355)],'Wrist','W, W','870 N each'),('r',905,[(303,440)],'Hand','16 motors','up to 1.4 Nm'),
('l',470,[(210,250)],'Waist, forward','F','210 Nm'),('l',590,[(200,313)],'Waist, sideways','M','158 Nm'),('l',700,[(199,347)],'Waist, turning','S','48 Nm'),('l',800,[(158,387),(185,392)],'Hip, two ways','F, M','210 and 158 Nm'),('l',905,[(158,420)],'Hip, turning','S','48 Nm'),('l',1010,[(150,466)],'Knee','L','300 Nm'),('l',1180,[(150,612),(166,640)],'Ankle, two ways','M, S','158 and 48 Nm')]
s='';h=''
for sd,y,P,t,m,p in R:
    ex=1130 if sd=='r' else 470
    for px,py in P:
        x0,y0=X(px),Y(py); s+=f'<path d="M{x0} {y0} L{ex-60 if sd=="r" else ex+60} {y} L{ex} {y}" fill="none" stroke="#ffb27a" stroke-width="1.6" opacity=".75"/><circle cx="{x0}" cy="{y0}" r="6" fill="#0b1018" stroke="#ff8a3c" stroke-width="3"/>'
    h+=f'<div class="b {sd}" style="top:{y-34}px;{"left:1150px" if sd=="r" else "right:1150px"}"><h3>{t}</h3><p><b>{m}</b> {p}</p></div>'
html=f'''<!doctype html><style>@font-face{{font-family:A;src:url({F}@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2);font-weight:100 900;font-stretch:62% 125%}}@font-face{{font-family:M;src:url({F}@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:{W}px;height:{H}px;background:radial-gradient(760px 900px at 50% 48%,#1b2433 0%,#0c1119 65%,#080b11 100%);position:relative;overflow:hidden}}svg,img{{position:absolute;left:0;top:0}}img{{left:350px;width:900px;height:1500px}}
.b{{position:absolute;color:#f4f1ea}}.l{{text-align:right}}h3{{font:750 30px/1.15 A;font-stretch:112%}}p{{font:500 24px/1.4 M;color:#93a0b2}}p b{{color:#ff8a3c;font-weight:500}}</style><body><img src="{im}"><svg width={W} height={H}>{s}</svg>{h}</body>'''
open('WORK/an.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport=dict(width=W,height=H)); g.goto('file://WORK/an.html'); g.wait_for_timeout(500); g.screenshot(path='WORK/anatomy.png',clip=dict(x=0,y=20,width=W,height=1460)); b.close()
