from director import *
R=BodyRobot(); m=model(); hang=R.hang; f=[(0,OPEN)]
import time; t=time.time()
p,i=run(m,10.2,(-.9,.0,-np.pi/2),[(0,(.775,0.)),(6.8,(.775,0.)),(8.4,(.765,.42))],[(0,hang[1])],[(0,hang[0])],f,vel=[(0,(0,0,0)),(1.0,(0,0,.52)),(4.0,(0,0,0))]); print(i,time.time()-t)
y=2*np.arctan2(p[:,6],p[:,3]); print('yaw',np.degrees(y[::50]).round(0),'xy',p[::50,:2].round(2).tolist())
