import numpy as np
from shapely.geometry import Point,Polygon,box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
RING=dict(  # r_out,r_in, boss r, boss at, notch w, notch r, screw ring r, screw d, standoff r
 S=dict(ro=29.2,ri=23.8,br=3.1,bp=29.6,nw=12.6,nr=28.05,sr=26.2,sd=1.8,so=2.1,ph=25.5),
 XS=dict(ro=20.4,ri=13.7,br=2.6,bp=20.9,nw=11.9,nr=19.25,sr=17.0,sd=1.8,so=2.1,ph=15.3),
 M=dict(ro=37.5,ri=29.1,br=3.9,bp=37.9,nw=16.6,nr=36.35,sr=32.4,sd=2.2,so=2.6,ph=31.2),
 F=dict(ro=54.9,ri=41.5,br=4.8,bp=55.6,nw=16.9,nr=53.75,sr=48.0,sd=2.7,so=3.1,ph=43.6))
def pol(r,a): a=np.radians(a); return r*np.cos(a),r*np.sin(a)
def outline(k):
    if k=='L': return Point(0,0).buffer(53,128)
    g=RING[k]; o=Point(0,0).buffer(g['ro'],128)-Point(0,0).buffer(g['ri'],128)
    for i in range(6): o=o-Point(*pol(g['bp'],15+60*i)).buffer(g['br'],48)
    return o-(box(-g['nw']/2,-g['ro']-5,g['nw']/2,-g['ri']+3-3)-Point(0,0).buffer(g['nr'],128))
def screws(k): 
    if k=='L': return [pol(32,45+90*i) for i in range(4)]
    return [pol(RING[k]['sr'],a) for a in(30,150,210,330)]
