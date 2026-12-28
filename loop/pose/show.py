from fit import *
def grips(R): 
    X=pts(torch.tensor(R['q']),torch.tensor(R['base'])).numpy(); return X[:,13],X[:,14],X
def show(R,ev=12):
    L,Rt,X=grips(R); print(R['slot'],'base',R['base'].mean(0).round(2),'mm',round(R['mm']))
    for i in range(0,R['T'],max(1,R['T']//ev)): q=R['q'][i]; print(' k%3d h %.2f lean %.2f wy %+.2f neck %+.2f %+.2f | L %s | R %s'%(R['ks'][i],*q[:5],L[i].round(2),Rt[i].round(2)),'Larm',q[5:12].round(1),'Rarm',q[12:19].round(1))
if __name__=='__main__':
    s=sys.argv[1]; det=json.load(open(f'det_{s}.json'))
    for a in sys.argv[2:]: r,n,y,bx,by=a.split(','); show(fit(s,int(r),int(n),float(y),det,bp=(float(bx),float(by))))
