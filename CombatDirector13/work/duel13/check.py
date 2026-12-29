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
races=json.loads((out/'roster.json').read_text())['race_by_id']
def bounds(i):
 return [(a,b,{1:[.16,.203,.168],2:[.135,.154,.138],3:[.102,.128,.102],4:[.102,.128,.102]}.get(a,[r]*3)[races[i]] if a==b else r) for a,b,r in B]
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
p=np.fromfile(d/'arena.bin','<f4').reshape(-1,30,21,3).astype(float).transpose(1,0,2,3)
T=np.arange(len(p[0]))/60
ev=np.loadtxt(out/'events.csv',delimiter=',',skiprows=1)
end=[len(T)]*30
for row in csv.DictReader((out/'finals.csv').open()):end[int(row['loser'])]=int(row['finish60'])+84
stats={};actual=[];mins={};allgaps={}
def save(k,v,i,j):
 z=np.argmin(v)
 if k not in mins or v[z]<mins[k][0]:mins[k]=[float(v[z]),i,j,float(T[z])]
def record(k,v,i,j):
 save(k,v,i,j)
 if min(v)<-.0002:print('overlap',k,i,j,round(min(v)*1000,2),T[v.argmin()])
for i,a in enumerate(p):
 stats[i]=[]
 for leg in (9,12):
  ids=np.where(a[:,leg,1]<.0950001)[0]
  blocks=np.split(ids,np.where(np.diff(ids)>1)[0]+1)
  stats[i].append(max(float(n(a[x,leg]-a[x[0],leg]).max()*1000) for x in blocks))
 stats[i].append(float(n(a[:,14]-a[:,15]-(a[:,16]-a[:,15])*(.041/.741)).max()*1000))
 s=a[:,19];shield=n(s).max()>.5;center=a[:,6]+.125*s
 for j,b in enumerate(p):
  m0=min(end[i],end[j]);a=p[i,:m0];b=b[:m0]
  if i!=j and n(a[:,0]-b[:,0]).min()>3.8:continue
  if i<j:
   gap=sep(a[:,15],a[:,16],b[:,15],b[:,16])-.026
   record('sword',gap,i,j)
   allgaps[i,j,2]=allgaps[j,i,2]=gap
   for k in np.where((abs(gap)<.0001)&np.r_[True,abs(gap[:-1])>=.0001])[0]:
    if k==len(T)-1:continue
    actual.append((k,i,j,2))
   if n(a[:,0]-b[:,0]).min()<2.8:
    save('body',np.minimum.reduce([sep(a[:,u],a[:,v],b[:,l],b[:,m])-r-h for u,v,r in bounds(i) for l,m,h in bounds(j)]),i,j)
  if shield:
   gap=diskcheck(s[:m0],center[:m0],b[:,15],b[:,16],.013)
   allgaps[i,j,1]=gap
   record('shield',gap,i,j)
   for k in np.where((abs(gap)<.0001)&np.r_[True,abs(gap[:-1])>=.0001])[0]:
    if k==len(T)-1:continue
    actual.append((k,min(i,j),max(i,j),1))
  gap=np.minimum.reduce([sep(a[:,15],a[:,16],b[:,u],b[:,v] if i!=j or u!=13 else .38*b[:,13]+.62*b[:,14])-r-.013 for u,v,r in bounds(j)])
  if gap.min()<-.001:
   print(i,j,min((float((sep(a[:,15],a[:,16],b[:,u],b[:,v] if i!=j or u!=13 else .38*b[:,13]+.62*b[:,14])-r-.013).min()),u,v) for u,v,r in bounds(j)))
  if i!=j:
   torso=sep(a[:,15],a[:,16],b[:,1],b[:,1])-[.16,.203,.168][races[j]]-.013
   allgaps[j,i,3]=torso
   for k in np.where((abs(torso)<.0001)&np.r_[True,abs(torso[:-1])>=.0001])[0]:actual.append((k,min(i,j),max(i,j),3))
  record('self' if i==j else 'other',gap,i,j)
planned=set()
for t,g,i,j,k,_ in ev:
 i,j,k,h=map(int,[i,j,k,round(t*60)])
 gap=allgaps[j,i,k][h]
 planned.add((h,min(i,j),max(i,j),k))
 if abs(gap)>.0001:print('miss',t,i,j,k,gap)
print('missing',planned-set(actual),'extra',set(actual)-planned)
print(mins,len(set(actual)&planned),np.max(list(stats.values()),axis=0))
(out/'metrics.json').write_text(json.dumps(dict(minimum_m_pair_time=mins,feet_and_grip_mm=stats,confirmed=len(set(actual)&planned),extra=len(set(actual)-planned)),indent=2))
