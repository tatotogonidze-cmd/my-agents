import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
n=lambda a:np.linalg.norm(a,axis=-1)
dot=lambda a,b:(a*b).sum(-1)
def sep(a,b,c,d):
 u=b-a;v=d-c;w=a-c
 A=dot(u,u);B=dot(u,v);C=dot(v,v);D=dot(u,w);E=dot(v,w)
 clip=lambda x:np.clip(x,0,1)
 t=clip((A*E-B*D)/np.maximum(A*C-B*B,1e-18))
 s=clip((B*t-D)/np.maximum(A,1e-18));t=clip((E+B*s)/np.maximum(C,1e-18))
 return n(w+s[:,None]*u-t[:,None]*v)
B=[(0,1,.128),(1,1,.16),(2,2,.135),(3,3,.102),(4,4,.102),(3,13,.071),(4,5,.071),(13,14,.072),(5,6,.072),(7,8,.1),(10,11,.1),(8,9,.08),(11,12,.08)]
def check(name):
 p=np.load(d/(name+'.npy'));t=np.arange(len(p))/240
 f=p[:,0,17];cen=p[:,0,6]+.125*f
 def disk(a,b,r):
  q=a-cen;v=b-a
  def ev(k):
   u=q+k[:,None]*v;h=dot(u,f)
   return np.hypot(np.maximum(abs(h)-.024,0),np.maximum(n(u-h[:,None]*f)-.275,0))
  l=np.zeros(len(a));h=l+1
  for j in range(22):
   m=(2*l+h)/3;r1=(2*h+l)/3
   w=ev(m)<ev(r1);h=np.where(w,r1,h);l=np.where(w,l,m)
  return np.minimum.reduce([ev(l),ev(h),ev(l*0),ev(l*0+1)])-r
 res={};cols={};details={}
 def keep(key,value,tag):
  v=value*1000
  if key not in cols or v.min()<cols[key].min():details[key]=str(tag)
  cols[key]=np.minimum(cols.get(key,v),v)
 for i in range(3):
  a=p[:,i];u=(a[:,16]-a[:,14])/.7
  g=a[:,14]+.144*u;cross=np.cross(np.cross(a[:,17],Y),u)*.064
  for j,k,r in B:
   keep('shield_body',disk(a[:,j],a[:,k],r),(i,j,k))
   for b in p.transpose(1,0,2,3)[i+1:]:
    for h,l,w in B:keep('body_body',sep(a[:,j],a[:,k],b[:,h],b[:,l])-r-w,(i,j,h))
  for label,c,e,r in [('blade',a[:,15],a[:,16],.013),('guard',g-cross,g+cross,.016)]:
   keep('shield_'+label+str(i),disk(c,e,r),i)
   for ix,b in enumerate(p.transpose(1,0,2,3)):
    if ix!=i:keep('weapons',sep(c,e,b[:,15],b[:,16])-r-.013,(i,ix))
    for j,k,h in B:
     q=b[:,k] if i!=ix or j!=13 else b[:,13]*.38+b[:,14]*.62
     keep(('self_' if ix==i else 'other_')+label,sep(c,e,b[:,j],q)-r-h,(i,ix,j,k))
  for j,k in [(5,6),(13,14)]:
   for h,l,r in [(0,1,.125),(1,1,.16),(2,2,.135)]:
    keep('forearm_body',sep(a[:,j],a[:,k],a[:,h],a[:,l])-.072-r,(i,j,h))
  keep('arms',sep(a[:,5],a[:,6],a[:,13],a[:,14])-.144,i)
  res[str(i)+'_feet_mm']=[float(n(a[:,j]-a[0,j]).max()*1000) for j in (9,12)]
  res[str(i)+'_bone_variation_mm']=1000*max(np.ptp(n(a[:,j]-a[:,k])) for j,k,r in B if j!=k)
 render=np.fromfile(d/'poses.bin','<f4').reshape(-1,3,19,3).astype(float) if name=='normal' else p
 vel=n(np.diff(p[:,:,14],axis=0))*240
 for moment,i in [(1.1,1),(3.1,2),(5.1,1)]:
  j=round(moment*240)
  res['hand_speed_m_s_'+str(moment)]=vel[j-1:j+1,i].tolist()
 res['grip_mm']=1000*n(render[:,:,14]-render[:,:,15]-(render[:,:,16]-render[:,:,15])*.055/.755).max()
 res['shield_offset_mm']=1000*abs(n(render[:,0,17]*.125)-.125).max()
 res['min_mm_time_s']={k:[round(float(a.min()),6),t[a.argmin()],details[k]] for k,a in cols.items()}
 res['contact_times']={k:t[abs(a)<.001].tolist() for k,a in cols.items() if k in ['shield_blade1','shield_blade2']}
 res['min_sword_shield_outside_0.15s_mm']={str(i):float(cols['shield_blade'+str(i)][np.minimum.reduce([abs(t-x) for x in [1.4,3.4,5.4]])>.15].min()) for i in (1,2)}
 print(name,res['min_mm_time_s'] if name=='normal' else {k:v for k,v in res['min_mm_time_s'].items() if v[0]<-.001},res['contact_times'])
 if name=='normal':
  np.savetxt(out/'separations.csv',np.column_stack([t,*cols.values()]),delimiter=',',header='time_s,'+','.join(cols),comments='',fmt='%.8f')
 return res
(out/'metrics.json').write_text(json.dumps({k:check(k) for k in ['normal','zero','strong']},indent=2))
