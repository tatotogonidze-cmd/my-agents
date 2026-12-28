import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
P=np.load(d/'arena.npy')
shots=[(0,30,0,600,1.57,.72,0,0),(5,7,270,414,1.51,.22,-4.16,1.15),(19,22,108,228,1.16,.23,4.19,6.13),(13,17,203,341,1.91,.42,-.1,-.27),(0,5,0,240,1.86,.56,-4.10,5.92)]
for i,(a,b,t,h,theta,e,x,z) in enumerate(shots):
 p=P[t:h,a:b,:17]-V(x,0,z)
 U=V(-math.sin(theta)*math.sin(e),math.cos(e),-math.cos(theta)*math.sin(e))
 R=V(math.cos(theta),0,-math.sin(theta))
 r=np.array([.15,.17,.16,.13,.13,.072,.075,.116,.104,.10,.116,.104,.10,.072,.07,.013,.013])
 lo=(p@U-r).min();hi=(p@U+r).max()
 print(i,'scale',min(568/(hi-lo),603/abs(p@R).max()),'focus',(hi+lo)/2/math.cos(e))
