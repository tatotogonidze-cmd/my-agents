import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
r={};base=np.load(d/'zero.npy')
for name in ['zero','normal','strong']:
 p=np.load(d/(name+'.npy'));a=np.loadtxt(out/(name+'.csv'),skiprows=1,delimiter=',')
 n=lambda x:np.linalg.norm(x,axis=-1)
 speeds=n(np.diff(p,axis=0))*240
 print(name,'elbows',speeds[:,:,13].max(0),'hands',speeds[:,:,14].max(0),'tips',speeds[:,:,16].max(0))
 dv=np.diff(a[:,3]);dw=np.diff(a[:,5]);F=1350*(a[:-1,2]-a[:-1,4])+104*(a[:-1,3]-a[:-1,5])
 residual=8*dv+F/240-a[1:,1]
 print('residual',max(abs(residual)))
 assert max(abs(residual))<1e-9
 assert n(p[:,1:]-base[:,1:]).max()<1e-9
 stats=[]
 for t in [1.4,3.4,5.4]:
  chunk=a[round(t*240):round((t+1.45)*240)]
  stats.append([t,chunk[0,1],*[(chunk[:,j].max()*1000,chunk[chunk[:,j].argmax(),0]) for j in (2,4)]])
 r[name]=dict(peaks=stats,head_mm=n(p[:,0,2]-base[:,0,2]).max()*1000,chest_mm=n(p[:,0,1]-base[:,0,1]).max()*1000,final_mm=n(p[-1]-p[0]).max()*1000,impulse_residual_Ns=max(abs(residual)))
 print(r[name])
 if name=='normal':np.ascontiguousarray(np.column_stack([a[::4,2],n(p[::4,0,1]-base[::4,0,1])])*1000,dtype='<f4').tofile(d/'hud.bin')
(out/'comparison.json').write_text(json.dumps(r,indent=2))