# numbers shared by the knee and elbow drives (twin rods, 180 degrees apart, straight between their pins)
import math
class D: pass
K=D(); H=92
K.r=24.5; K.c=(3.0,655.0); K.a=(0.0,460.0); K.top=H-52.0; K.bot=H-37.5; K.mid=60.0; K.lim=(0,120)
K.pin=15; K.eye=14.5; K.pt=16; K.et=15; K.t=8.0; K.w=11.0; K.back=-1   # rods lie on the -x side
E_=D(); E_.r=17.0; E_.c=(1.0,1121.0); E_.a=(0.0,1020.0); E_.top=232.6; E_.bot=223.0; E_.mid=-60.0; E_.lim=(-120,0)
E_.pin=12; E_.eye=12.5; E_.pt=12; E_.et=12.5; E_.t=7.0; E_.w=8.0
def phase(d):
    "angles of pins A and B at joint 0, measured from up toward the back, and rod direction"
    v=(d.c[0]-d.a[0],d.c[1]-d.a[1]); a0=math.degrees(math.atan2(*v)); d.L=math.hypot(*v); d.a0=a0
    # joint angle +q (knee) turns a shin vector toward the front (angle falls); elbow angle -q turns it toward the back
    d.pa=a0-90+d.mid; d.pb=d.pa+180
    return d
for d in(K,E_): phase(d)
def pin(d,which,base,q=0):
    t=math.radians((d.pa if which==0 else d.pb)-q); b=d.c if base=='c' else d.a
    return (b[0]+d.r*math.sin(t),b[1]+d.r*math.cos(t))
def sinth(d,q): return abs(math.cos(math.radians(q-d.mid)))
def force(d,T,q): return T*1000/(2*d.r*sinth(d,q))     # N in each rod, equal share
if __name__=='__main__':
    for d,T in((K,(200,300)),(E_,(60,158))):
        print(d.pa,d.pb,d.L,'tilt deg',math.degrees(math.atan((d.bot-d.top)/d.L)))
        for q in range(d.lim[0],d.lim[1]+1,20 if d is K else 25): print(q,round(sinth(d,q),3),[round(force(d,t,q)) for t in T],[round(v,1) for v in pin(d,0,'c',q)])
