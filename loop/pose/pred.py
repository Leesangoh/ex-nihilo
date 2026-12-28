from auto import *
s,k,bx,by,yaw,l0,dm=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:8]); det=json.load(open(f'det_{s}.json')); ks=[k]; cap=cv2.VideoCapture('WORK/sync/loop.mp4'); cap.set(1,S[s][0]+k); f=cap.read()[1]; import fit as FT; FT.SC=1.09; FT.DZ=.02; FT.SH=.16; FT.SZ=.31
for i,d in enumerate(det[str(k)]):
    K=np.array(d['k']); [cv2.circle(f,tuple(int(v) for v in K[j,:2]),5,(80,255,80),-1) for j in range(11) if K[j,2]>.4]; cv2.putText(f,str(i),(int(d['box'][0]),int(d['box'][1])+24),0,.9,(0,200,0),2)
for z,r,n in slots(s,ks,dm,(bx,by)):
    q=P0[None].clone(); q[:,1]=l0; X=pts(q,torch.tensor([[bx,by,yaw]],dtype=torch.float32))+torch.tensor([*slot(r,n),0.],dtype=torch.float32); p,_=proj(X,cam(s,ks)); p=p[0].numpy().astype(int); cv2.line(f,tuple(map(int,p[5])),tuple(map(int,p[6])),(0,0,255),3); cv2.line(f,tuple(map(int,(p[5]+p[6])//2)),tuple(map(int,(p[3]+p[4])//2)),(0,0,255),3); cv2.putText(f,f'{r},{n}',tuple(map(int,(p[3]+p[4])//2)),0,.9,(0,0,255),2)
cv2.imwrite(f'pred_{s}.jpg',f)
