import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
n=lambda x:np.linalg.norm(x,axis=-1)
zero=np.load(d/'zero.npy')
R={}
for name in ['normal','zero','strong']:
 p=np.load(d/(name+'.npy'))
 a=np.loadtxt(out/(name+'.csv'),delimiter=',',skiprows=1)
 assert n(p[:,1:]-zero[:,1:]).max()<1e-12
 res={}
 for j,m,ks,ds in [(2,8,1350,104),(7,5,1040,78)]:
  force=ks*(a[:,j]-a[:,j+2])+ds*(a[:,j+1]-a[:,j+3])
  err=m*np.diff(a[:,j+1])+force[:-1]/240-a[1:,j-1]
  assert max(abs(err))<1e-9
  res['shield' if j==2 else 'sword']=[1000*a[:,j].max(),a[a[:,j].argmax(),0],max(abs(err))]
 assert np.allclose(a[a[:,1]+a[:,6]>0,0],[1.4,1.8]) if name!='zero' else not a[:,[1,6]].any()
 res['chest_mm']=1000*n(p[:,0,1]-zero[:,0,1]).max()
 res['end_mm']=1000*n(p[-1]-p[0]).max()
 R[name]=res
 print(name,res)
f=np.fromfile(d/'poses.bin','<f4').reshape(-1,3,19,3).astype(float)
p=f[216];q=f[168]
A=p[0,14];B=p[2,14];u=unit(p[0,16]-A);v=unit(p[2,16]-B)
L=np.stack([u,-v],axis=1);a,b=np.linalg.lstsq(L,B-A,rcond=None)[0]
w=A+a*u;z=B+b*v
s=q[1,16]+.013*q[1,17];center=q[0,6]-.125*q[1,17]
R['float32']=dict(from_grips_m=[a,b],angle_deg=math.degrees(math.acos(abs(u@v))),cross_gap_mm=1000*(length(w-z)-.026),point_m=((w+z)/2).tolist(),shield_gap_mm=1000*((center-s)@q[1,17]-.024))
print(R['float32'])
for ix,(theta,e,sc,poses) in enumerate([(1.57,.145,222,f[::4]),(1.91,.293,198,f[96:336])]):
 right=V(math.cos(theta),0,-math.sin(theta));forward=V(math.sin(theta)*math.cos(e),math.sin(e),math.cos(theta)*math.cos(e));up=np.cross(forward,right)
 m=poses[:,:,:17]-Y*1.06
 r=np.array([.15,.17,.16,.13,.13,.072,.075,.116,.104,.10,.116,.104,.10,.072,.07,.013,.013])
 top=(348-sc*(m@up+r)).min();bottom=(348-sc*(m@up-r)).max()
 print('camera',ix,top,bottom)
 R['view'+str(ix)]=[top,bottom]
(out/'audit.json').write_text(json.dumps(R,indent=2))
