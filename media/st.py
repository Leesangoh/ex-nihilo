import gzip,base64,json,numpy as np,sys
def load(p):
    r=gzip.decompress(base64.b64decode(open(p).read().split(',',1)[1])); d,i=json.JSONDecoder().raw_decode(r[:4000000].decode('latin1')); return d,r[len(r[:4000000].decode('latin1')[:i].encode('latin1')):]
if __name__=='__main__':
    d,b=load(sys.argv[1]); print(len(b),b[:32]); 
    def w(o,k,n=0):
        t=str(o); print('  '*n+k,type(o).__name__,len(o) if hasattr(o,'__len__') else '',t[:150] if not isinstance(o,dict) or len(t)<150 else '')
        if isinstance(o,dict) and n<3: [w(v,a,n+1) for a,v in o.items()]
        if isinstance(o,list) and o and isinstance(o[0],dict) and n<3: w(o[0],'[0]',n+1)
    w(d,'root')
