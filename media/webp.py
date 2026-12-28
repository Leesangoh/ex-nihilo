"""webp.py NAME : rendered pictures with clear background -> looping animated picture for the README"""
import sys,glob,numpy as np,cv2,subprocess,json
from PIL import Image,ImageDraw,ImageFont
BG=np.array([13,17,23],np.float32); OUT='WORK/ex-nihilo/docs/img/'
FT=lambda s,w='Medium': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def rd(s,crop=None):
    L=[]
    for f in sorted(glob.glob(f'r_{s}/*.png')):
        a=np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); 
        if crop: a=a[crop[1]:crop[3],crop[0]:crop[2]]
        al=a[...,3:]/255; L.append((a[...,:3]*al+BG*(1-al)).round().astype(np.uint8))
    return L
def save(name,F,fps,q=80):
    h,w=F[0].shape[:2]; w-=w%2; h-=h%2
    L=[Image.fromarray(f[:h,:w]) for f in F]; D=[]; K=[]
    for f in L:                                                              # a held picture is one long one
        if K and f is not None and np.array_equal(np.asarray(f),np.asarray(K[-1])): D[-1]+=round(1000/fps)
        else: K.append(f); D.append(round(1000/fps))
    K[0].save(OUT+name+'.webp',save_all=True,append_images=K[1:],duration=D,loop=0,quality=q,method=4,kmin=0,kmax=1); import os; print(name,w,h,len(F),round(os.path.getsize(OUT+name+'.webp')/1e6,2),'MB',flush=True)
def text(F,items):
    """items: x, y, text, size, colour, anchor"""
    h,w=F[0].shape[:2]; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for x,y,t,s,c,a in items: d.text((x,y),t,font=FT(s,'SemiBold' if c=='#f0f3f6' else 'Regular'),fill=c,anchor=a)
    o=np.asarray(im).astype(np.float32); al=o[...,3:]/255; ys,xs=np.where(al[...,0]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; R=[]
    for f in F:
        f=f.copy(); f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-al[y0:y1,x0:x1])+o[y0:y1,x0:x1,:3]*al[y0:y1,x0:x1]).astype(np.uint8); R.append(f)
    return R
W_,G_='#f0f3f6','#9aa4b0'
def pad(F,top=0,bot=0,l=0,r=0): return [cv2.copyMakeBorder(f,top,bot,l,r,cv2.BORDER_CONSTANT,value=[int(x) for x in BG]) for f in F]
def bounds(s):
    a=np.max([np.asarray(Image.open(f).convert('RGBA'))[...,3] for f in sorted(glob.glob(f'r_{s}/*.png'))],0); y,x=np.where(a>8); return x.min(),y.min(),x.max(),y.max()
N=sys.argv[1]
if N=='bounds':
    for d in sorted(glob.glob('r_*/')): print(d,bounds(d[2:-1]))
if N=='motor_build': F=rd(N); save(N,F+[F[-1]]*14+F[::-2]+[F[0]]*8,18)
if N=='motor_run': save(N,rd(N),18)
if N=='robot_build': F=rd(N)[14:]; save(N,F+[F[-1]]*30,18)
if N=='wrist_run': save(N,rd(N,(100,86,320,482)),18)
if N=='hand_build': F=rd(N); save(N,[F[0]]*10+F+[F[-1]]*16+F[::-1],18)
if N in('hand_move','hand_pinch','hand_xray'): save(N,rd(N),15)
if N=='motor_family':
    F=pad([f[20:322] for f in rd(N)],0,86); L=json.load(open('fam.json')); it=[]
    for x,n,u in L: it+=[(x,F[0].shape[0]-74,n,20,W_,'ma'),(x,F[0].shape[0]-46,u,16,G_,'ma')]
    save(N,text(F,it),18)
if N=='stress':
    P=[('knee_crank_300','Knee crank','300 Nm','50'),('hip_link_pitch','Hip link','210 Nm','20'),('knee_lever_300','Knee lever','300 Nm','30'),('shoulder_ball_158','Shoulder ball','158 Nm','50'),('elbow_crank_158','Elbow crank','158 Nm','20'),('foot_frame_158','Foot frame','158 Nm','3')]
    SF=json.load(open('sf.json')); pan=[]
    for s,n,l,g in P:
        F=pad(rd('stress_'+s),0,64); h=F[0].shape[0]; F=text(F,[(24,h-58,n,20,W_,'la'),(24,h-31,f'{l} load, safety factor {SF[s]:.2f}',15,G_,'la'),(456,h-31,f'bending drawn ×{g}',13,G_,'ra')]); pan.append(F)
    K=list(range(26))+[25]*10+list(range(25,-1,-1))+[0]*6; A=[np.vstack([np.hstack([p[k] for p in pan[:3]]),np.hstack([p[k] for p in pan[3:]])]) for k in K]
    h,w=A[0].shape[:2]; A=[cv2.resize(a,(1080,int(h*1080/w)),interpolation=cv2.INTER_AREA) for a in A]; save(N,A,18,86)

if N=='clips':
    R='WORK/ex-nihilo/'
    def grab(f,a,b,w,fps):
        h={960:540,640:360}[w]; o=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',R+f,'-vf',f'fps={fps},scale={w}:{h}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout; return list(np.frombuffer(o,np.uint8).reshape(-1,h,w,3))
    L='loop/loop_in_simulation.mp4'; save('hero',sum([grab(L,a,b,960,14) for a,b in ((20.6,22.7),(2.0,3.9),(29.9,32.1),(60.0,62.2))],[]),14,74)
    F='film/dish_hall_film.mp4'; save('cup',grab(F,12.9,19.2,640,14),14,76); save('plate',grab(F,20.2,26.8,640,14),14,76)
