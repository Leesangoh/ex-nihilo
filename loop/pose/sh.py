import sys; w=sys.argv[1]; idx=[int(i) for i in sys.argv[2:]]; sys.argv=['x']; sys.path.insert(0,'WORK/pose')
from show import *; import pickle
R=pickle.load(open(f'WORK/pose/fit_{w}.pkl','rb')); [show(R[i],10) for i in idx]
