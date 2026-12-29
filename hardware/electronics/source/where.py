import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); nets=sorted({p.GetNetname() for p in b.GetPads() if p.GetNetname()})
def near(x,y,n):
    P=min((p for p in b.GetPads() if p.GetNetname()==n),key=lambda p:(p.GetPosition().x/1e6-100-x)**2+(100-p.GetPosition().y/1e6-y)**2); return P.GetParentFootprint().GetReference()+'.'+P.GetNumber()
for l in open('f.txt'):
    if l[0]!='F': continue
    a=l.split('|'); h=a[0].split(); n=nets[int(h[1])]; print(n,'reach',h[3],near(float(h[5]),float(h[6]),n),'->',[near(*map(float,q.split()[:2]),n) for q in a[1:]][:6])
