import json,sys,base64,numpy as np
sys.path.insert(0,'WORK/cadgen')
from rend import *
B=lambda s,t:np.frombuffer(base64.b64decode(s),t)
def load(f='WORK/tmp5931/b.json',skip=(),only=None):
    d=json.load(open(f)); it=[]
    for b in d['bodies']:
        n=b['id'].split('#')[-1]
        if any(n.startswith(s) for s in skip) or (only and not any(n.startswith(s) for s in only)): continue
        s=d['shapes'][b['shape']]; V=B(s['positions'],'<f4').reshape(-1,3).astype(float); T=B(s['indices'],'<u4').reshape(-1,3).astype(np.int64)
        N=B(s['normals'],'<f4').reshape(-1,3).astype(float)
        M=np.array(b['matrix'],float).reshape(4,4).T; V=V@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
        c=np.tile(hexc(b.get('color') or '#999999'),(len(T),1))
        for q,f_ in zip(s['faces'],b.get('faces') or []):
            if f_.get('color'): c[q['first']:q['first']+q['count']]=hexc(f_['color'])
        it.append((V,T,c,N[T]))
    return it
def pics(it,views,path,size=(560,1200),box=None,flat=False,ss=2):
    ims=[render(it,v,size,(box[i] if isinstance(box,list) else box),flat=flat,ss=ss) for i,v in enumerate(views)]
    o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(path)
if __name__=='__main__':
    it=load()
    if 'full' in sys.argv: pics(it,['front','left','iso','isoback'],'WORK/tmp5931/full.png')
    if 'flat' in sys.argv: pics(it,['front','left','iso','back'],'WORK/tmp5931/flat.png',flat=True)
    if 'close' in sys.argv:
        pics(it,['iso','front','isoback'],'WORK/tmp5931/c1.png',(700,700),[((0,0,1490),260),((60,0,1300),480),((0,0,1300),480)])
        pics(it,['iso','front','isoback'],'WORK/tmp5931/c2.png',(700,700),[((0,0,900),420),((0,0,900),420),((0,0,900),420)])
        pics(it,['iso','left','isoback'],'WORK/tmp5931/c3.png',(700,700),[((-100,0,460),300),((100,0,460),300),((100,0,460),300)])
        pics(it,['iso','front','left'],'WORK/tmp5931/c4.png',(700,700),[((-235,-20,720),260),((245,-20,720),260),((245,-20,720),260)])
        pics(it,['iso','front','left'],'WORK/tmp5931/c5.png',(700,700),[((-100,-40,60),300),((100,-40,60),300),((100,-40,60),300)])
