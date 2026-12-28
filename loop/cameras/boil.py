import cv2,json,numpy as np,sys
S=json.load(open('shots.json')); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); W,H=1286,724
xy=np.dstack(np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)))
def ch(a,b):
    ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)]; f=D.calc(ga,gb,None); w=cv2.remap(b,xy+f,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return np.abs(w.astype(np.int16)-a).mean(2)
c=cv2.VideoCapture('loop.mp4')
def film(k): c.set(1,S['D'][0]+k); return cv2.resize(c.read()[1],(W,H),interpolation=cv2.INTER_AREA)
rd=lambda d:(lambda k:cv2.resize(cv2.imread(f'{d}/D_{k:04d}.png'),(W,H),interpolation=cv2.INTER_CUBIC))
R={'ceiling':(slice(0,300),slice(700,1286)),'wall/crowd':(slice(300,420),slice(620,1286)),'counter':(slice(430,560),slice(900,1200))}
import os
for n,g,st in (('film',film,1),('final',rd('f10'),1),('final avg',rd('f10f'),1),('preview (every 2nd)',rd('p1'),2)):
    if n=='final avg' and not os.path.isdir('f10f'): continue
    A=[ch(g(k),g(k+st)) for k in range(4,22,2)]; print(n,{r:(round(float(np.mean([a[s].mean() for a in A])),2),round(float(np.mean([np.percentile(a[s],95) for a in A])),1)) for r,s in R.items()})
