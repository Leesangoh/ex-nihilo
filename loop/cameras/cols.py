import json,numpy as np
J=json.load(open('cams_all.json'))
def ray(s,k,u,v=540):
    C=J['cams'][s]; k=k%len(C['c']); R=np.array(C['R'][k]); return np.array(C['c'][k]),R.T@np.array([(u-960)/C['f'],(v-540)/C['f'],1.])
for s,k,us in (('A',0,(630,1450,1890)),('A',235,()),('D',228,(250,770,1080,1355,1510,1640,1870)),('E',0,(225,1875)),('E',460,(660,1305,1500//1)),('B',0,(1170,))):
    for u in us:
        c,d=ray(s,k,u); print(s,k,u,{y:round(float(c[0]+d[0]*(y-c[1])/d[1]),1) for y in (-30.4,-18.8,-7.1)})
def ground(s,k,u,v,z=0): c,d=ray(s,k,u,v); return (c+d*(z-c[2])/d[2]).round(2)
print('robot feet A', ground('A',0,1085,915),ground('A',0,570,920),ground('A',0,1040,728),'dock plate',ground('A',0,865,870),ground('A',0,960,870),ground('A',0,865,835),'post top..', ground('A',0,858,600),'P label',ground('A',0,890,737))
print('D feet',ground('D',228,1500,985),ground('D',228,1460,955),'dock foot',ground('D',228,890,860))
