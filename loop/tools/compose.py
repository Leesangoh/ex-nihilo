"""python compose.py FRAMES_DIR OUT.mp4 SHOTS [panel height]: the film left, our render right, picture by picture"""
import cv2,json,sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
d,out,shots=sys.argv[1:4]; ph=int(sys.argv[4]) if len(sys.argv)>4 else 540; pw=ph*16//9; W,H=pw*2,(ph*124//100)//4*4; Y0=int(ph*.185); S=json.load(open('shots.json')); FONT='/usr/local/lib/python3.13/site-packages/bpy/5.3/datafiles/fonts/Inter.woff2'
def f(s): 
    try: return ImageFont.truetype(FONT,s)
    except Exception: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
im=Image.new('RGB',(W,H),(8,8,9)); g=ImageDraw.Draw(im); y=Y0; u=ph/540
for x,t in ((pw/2,'Figure, The Loop'),(pw*1.5,'Ours, simulation')): g.text((x,y-58*u),t,font=f(int(30*u)),fill=(240,240,240),anchor='mm')
for x,t in ((pw/2,'real robots, video by Figure AI'),(pw*1.5,'own robot design, foreground motion retargeted from the film')): g.text((x,y-24*u),t,font=f(int(17*u)),fill=(150,150,152),anchor='mm')
LIM=json.loads(os.environ.get('LIM','{}')); BG=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); cap=cv2.VideoCapture('loop.mp4'); Q=[1,5,15,30,50,70,85,95,99]
def lut(s):          # one tone curve per shot: our brightness spread follows the film's
    a,b=S[s]; R,O=[],[]
    for k in np.linspace(4,b-a-5,7).astype(int):
        p=f'{d}/{s}_{k:04d}'; p=next((p+e for e in ('.jpg','.png') if os.path.exists(p+e)),None)
        if p is None: continue
        cap.set(1,a+k); R.append(cv2.resize(cv2.cvtColor(cap.read()[1],cv2.COLOR_BGR2GRAY),(320,180))); O.append(cv2.resize(cv2.imread(p,0),(320,180)))
    q=np.percentile(np.array(O),Q); r=np.percentile(np.array(R),Q); q=np.maximum.accumulate(q+np.arange(len(q))*.01); x=np.r_[0,q,255.1]; y=np.r_[0,r,255]; c=np.interp(np.arange(256),x,y); k=np.hanning(41); k/=k.sum(); c=np.convolve(np.pad(c,20,mode='edge'),k,'valid'); c=.75*c+.25*np.arange(256); return np.clip(np.maximum.accumulate(c),0,255).astype(np.uint8)
v=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24000/1001 -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -movflags +faststart {out}'.split(),stdin=subprocess.PIPE); miss=0
for s in shots:
    a,b=S[s]; b=min(b,a+LIM.get(s,9999)); L=lut(s); cap.set(1,a); last=None
    for k in range(b-a):
        r=cv2.resize(cap.read()[1],(pw,ph),interpolation=cv2.INTER_AREA); p=f'{d}/{s}_{k:04d}'; p=next((p+e for e in ('.jpg','.png') if os.path.exists(p+e)),None)
        if p:
            o=cv2.imread(p); o=cv2.resize(o,(pw,ph),interpolation=cv2.INTER_AREA if o.shape[0]>=ph else cv2.INTER_CUBIC); g_=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); 
            if o is not None and not hasattr(sys,'_raw'): o=cv2.addWeighted(o,.55,cv2.cvtColor(g_,cv2.COLOR_GRAY2BGR),.45,0)
            last=cv2.LUT(o,L)
        else: miss+=1
        F=BG.copy(); F[Y0:Y0+ph,:pw]=r; F[Y0:Y0+ph,pw:]=last if last is not None else 0; F[Y0:Y0+ph,pw-1:pw+1]=8; v.stdin.write(F.tobytes())
v.stdin.close(); v.wait(); print(out,'missing',miss)
