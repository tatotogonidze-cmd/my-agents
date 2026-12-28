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
def diskcheck(f,cen,a,b,r):
  q=a-cen;v=b-a
  def ev(k):
   u=q+k[:,None]*v;h=dot(u,f)
   return np.hypot(np.maximum(abs(h)-.024,0),np.maximum(n(u-h[:,None]*f)-.275,0))
  l=np.zeros(len(a));h=l+1
  for j in range(22):
   m=(2*l+h)/3;r1=(2*h+l)/3
   w=ev(m)<ev(r1);h=np.where(w,r1,h);l=np.where(w,l,m)
  return np.minimum.reduce([ev(l),ev(h),ev(l*0),ev(l*0+1)])-r

from sim import names,blade,rad,finish,block
P=np.load(d/'poses.npy');F=np.fromfile(d/'poses.bin','<f4').reshape(9,205,2,17,3).astype(float)
summary=[];T=np.arange(817)/240
with open(out/'contacts.csv','w',newline='') as file:
 writer=csv.writer(file);writer.writerow(['pair','seconds','shield_mm','chest_mm','weapons_mm','other_mm','self_mm'])
 for h,p in enumerate(P):
  x,y=divmod(h,3);a,b=p.transpose(1,0,2,3)
  shield=diskcheck(-X,b[:,6]-.125*X,a[:,15],a[:,16],.013)
  chest=sep(a[:,15],a[:,16],b[:,1],b[:,1])-rad[y]-.013
  weapons=sep(a[:,15],a[:,16],b[:,15],b[:,16])-.026
  other={};own={};ground=[];grip=[];bones=[];slip=[]
  for i,j in enumerate((x,y)):
   q=p[:,i];r=F[h,:,i];tip=q[:,16];u=(q[:,16]-q[:,14])/blade[j]
   cen=q[:,6]+(.125 if not i else -.125)*X
   own[str(i)+'disk']=diskcheck(X,cen,q[:,15],tip,.013)
   ground.extend([tip[:,1]-.013,cen[:,1]-.275])
   grip.append(n(r[:,14]-r[:,15]-(r[:,16]-r[:,15])*((.031 if j==2 else .046)/(blade[j]+(.031 if j==2 else .046)))).max()*1000)
   slip.extend([n(q[:,k]-q[0,k]).max()*1000 for k in [9,12]])
   bones.extend([np.ptp(n(q[:,k]-q[:,l]))*1000 for k,l in [(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12)]])
   for ix,jx in enumerate((x,y)):
    m=p[:,ix]
    for k,l,w in B:
     if k==l==1:w=rad[jx]
     if k==l==2:w=[.132,.154,.138][jx]
     if k==l and k in [3,4]:w=[.092,.128,.106][jx]
     if not i and ix and k==l==1:continue
     end=m[:,l] if ix!=i or k!=13 else .38*m[:,13]+.62*m[:,14]
     (own if i==ix else other)[str(i)+'s'+str(k)+'-'+str(l)]=sep(q[:,15],tip,m[:,k],end)-.013-w
  def lowest(vals):
   k=min(vals,key=lambda k:vals[k].min());v=vals[k]
   return [k,round(float(v.min()*1000),4),T[v.argmin()]]
  g=np.minimum.reduce(list(other.values()));z=np.minimum.reduce(list(own.values()))
  writer.writerows(zip([h]*len(T),T,shield*1000,chest*1000,weapons*1000,g*1000,z*1000))
  row=dict(pair=[names[x],names[y]],events=[],other=lowest(other),own=lowest(own),swords_mm=weapons.min()*1000,ground_mm=np.min(ground)*1000,grip_mm=max(grip),slip_mm=max(slip),bones_mm=max(bones))
  for t,v in [(block[x],shield),(finish[x],chest)]:
   ids=np.where(v<1e-7)[0]
   row['events'].append([T[ids[0]] if len(ids) else None,T[ids[-1]] if len(ids) else None,round(float(1000*v.min()),5),h*3.4+t,n(a[round(t*240),16]-a[round(t*240),15])])
  print('extrema',T[shield.argmin()],[(k,round(float(v.min()*1000))) for k,v in own.items() if v.min()<0])
  print(h,[(round(float(e[0] or 0),4),e[2]) for e in row['events']],lowest(other),lowest(own),round(float(row['ground_mm']),1),round(float(row['bones_mm']),2))
  summary.append(row)
(out/'metrics.json').write_text(json.dumps(summary,indent=2))
