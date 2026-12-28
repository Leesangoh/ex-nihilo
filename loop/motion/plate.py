from stage import *
def onz(k,p,z,sl='4,8'):
    for d in np.arange(6,16,.005):
        q=ray('F',sl,k,p,d)
        if q[2]<z: return q
if __name__=='__main__': print('pink plate',np.median([onz(k,p,.915) for k,p in {0:(1440,955),20:(1255,952),40:(1070,950),60:(928,950),80:(765,955),100:(550,965)}.items()],0).round(3),[onz(k,p,.915).round(2).tolist() for k,p in {0:(1440,955),40:(1070,950),60:(928,950),100:(550,965)}.items()]); print('bowl k0',onz(0,(1425,950),.93).round(3),'orange',onz(60,(1300,775),.915,'5,8').round(2),'wavy',onz(60,(1600,775),.915,'5,8').round(2))
