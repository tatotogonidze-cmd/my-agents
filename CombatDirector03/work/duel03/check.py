import numpy as np,pathlib,json,csv
d=pathlib.Path(__file__).parent;o=d.parents[1]/'outputs/CombatDirector03'
P=np.load(d/'poses.npy');t=np.arange(len(P))/240
n=lambda x:np.linalg.norm(x,axis=-1)
def sample(a,b,k=21):return a[:,None]+(b-a)[:,None]*np.linspace(0,1,k)[None,:,None]
def disk(v,c):
 q=v-c[:,None];return np.hypot(np.maximum(abs(q[:,:,0])-.024,0),np.maximum(n(q[:,:,1:])-.275,0)).min(1)
def dist(v,a,b):
 q=v-a[:,None];u=(b-a)[:,None];return n(q-u*np.clip((q*u).sum(2)/np.maximum((u*u).sum(2),1e-12),0,1)[:,:,None]).min(1)
R={};data={}
def save(key,a):
 data[key]=a*1000;R[key]=[round(a.min()*1000,5),round(t[a.argmin()],6)]
 if a.min()<-.000001 or 'block' in key:print(key,R[key])
B=[(0,1,.125),(1,1,.16),(2,2,.135),(3,3,.102),(4,4,.102),(3,13,.071),(4,5,.071),(13,14,.072),(5,6,.072),(7,8,.1),(10,11,.1),(8,9,.08),(11,12,.08)]
for i,s in enumerate([1,-1]):
 a=P[:,i];b=P[:,1-i];tag=str(i)+'_'
 c=a[:,6]+[s*.125,0,0];e=b[:,6]-[s*.125,0,0]
 u=(a[:,16]-a[:,14])/.7
 v=sample(a[:,15],a[:,16],101)
 cross=np.stack([-u[:,1],u[:,0],u[:,2]],1)
 guard=sample(a[:,14]+.144*u-.064*cross,a[:,14]+.144*u+.064*cross)
 for name,m,r in [('blade',v,.013),('cross',guard,.016)]:
  save(tag+name+'block',disk(m,e)-r)
  save(tag+name+'ownshield',disk(m,c)-r)
  save(tag+name+'enemy',np.minimum.reduce([dist(m,b[:,j],b[:,k])-h-r for j,k,h in B]))
  for j,k,h in B:
   if j!=13:save(tag+name+str(j)+str(k),dist(m,a[:,j],a[:,k])-h-r)
  save(tag+name+'self',np.minimum.reduce([dist(m,a[:,j],a[:,k])-h-r for j,k,h in B if j!=13]))
  save(tag+name+'forearm',dist(m,a[:,13],a[:,13]*.38+a[:,14]*.62)-.072-r)
  save(tag+name+'swords',dist(m,b[:,15],b[:,16])-r-.013)
 for name,z in [('self',a),('enemy',b)]:
  for j,k,h in B:
   save(tag+'shield'+name+str(j)+'-'+str(k),disk(sample(z[:,j],z[:,k]),c)-h)
 for j,k in [(5,6),(13,14)]:save(tag+'armtorso'+str(j),dist(sample(a[:,j],a[:,k]),a[:,0],a[:,1])-.198)
 for j in (9,12):
  plant=np.where(a[:,j,1]<.09500001)[0];runs=np.split(plant,np.where(np.diff(plant)>1)[0]+1)
  R[tag+'stance'+str(j)]=[[round(t[r[0]],5),round(t[r[-1]],5),round(n(a[r,j]-a[r[0],j]).max()*1000,6)] for r in runs]
 f=np.fromfile(d/'poses.bin','<f4').reshape(-1,2,17,3)[:,i].astype(float)
 R[tag+'grip_max_mm']=float(1000*n(f[:,14]-f[:,15]-(f[:,16]-f[:,15])*.055/.755).max())
 g=data[tag+'bladeblock'];ids=np.where(g<.001)[0]
 for r in np.split(ids,np.where(np.diff(ids)>1)[0]+1):
  if len(r):print('contact',i,t[r[0]],t[r[-1]],n(a[r,16,1:]-e[r,1:]).max())
 if i:
  for k in ['bladeblock','bladeenemy','bladeswords']:
   q=data[tag+k][:310];print('miss',k,q.min(),t[q.argmin()])
save('shields',np.abs(P[:,0,6,0]-P[:,1,6,0])-.298)
audit={}
for i,s in enumerate([1,-1]):
 a=P[:,i];b=P[:,1-i];tag=str(i)+'_'
 m=sample(a[:,5],a[:,6])
 save(tag+'forearms',dist(m,a[:,13],a[:,14])-.144)
 for j,k in [(5,6),(13,14)]:
  m=sample(a[:,j],a[:,k])
  for h,r in [(1,.16),(2,.135)]:save(tag+'arm'+str(j)+'to'+str(h),dist(m,a[:,h],a[:,h])-.072-r)
 f=np.fromfile(d/'poses.bin','<f4').reshape(-1,2,17,3)[:,i].astype(float)
 assert not ((a[:,9,1]>.095001)&(a[:,12,1]>.095001)).any()
 audit[tag+'shield_offset_error_mm']=1000*abs(n(f[:,6]-a[::4,6])-0).max()
 audit[tag+'bone_variation_mm']=1000*max(np.ptp(n(a[:,j]-a[:,k])) for j,k in [(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12)])
 audit[tag+'return_mm']=n(a[0]-a[-1]).max()*1000
 audit[tag+'attack_max_speed']=n(np.diff(a[:,16],axis=0)).max()*240
 audit[tag+'step_range_mm']=np.ptp(a[:,9,0])*1000
 audit[tag+'min_separations']={k:R[tag+k] for k in ['bladeself','bladeforearm','bladeenemy','bladeswords','bladeownshield','crossforearm']}
 audit[tag+'grip_mm']=R[tag+'grip_max_mm']
 audit[tag+'stance_error_mm']=max(v[2] for j in [9,12] for v in R[tag+'stance'+str(j)])
audit['events']=[]
for sec,i in [(1.8,1),(4.2,0),(5.3,1)]:
 a=P[round(sec*240)];s=1-2*i;cen=a[1-i,6]-[s*.125,0,0]
 q=a[i,16]+[s*.013,0,0];f=a.astype('f').astype(float)
 audit['events'].append([sec,7+2*sec,q.tolist(),n(q[1:]-cen[1:])*1000,(s*(f[1-i,6,0]-f[i,16,0])-.162)*1000])
audit['miss_mm']={k:float(data['1_'+k][:310].min()) for k in ['bladeblock','bladeenemy','bladeswords']}
print(json.dumps(audit))
(o/'audit.json').write_text(json.dumps(audit,indent=2))
with open(o/'contacts.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['seconds',*data]);w.writerows(zip(t,*data.values()))
(o/'metrics.json').write_text(json.dumps(R,indent=2))