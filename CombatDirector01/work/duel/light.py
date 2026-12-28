import os,sys,math,struct,pathlib,csv,json,ctypes as c
K=c.windll.kernel32
K.SetPriorityClass(-1,0x4000)
def avail():
 x=(c.c_ulonglong*8)();x[0]=64;K.GlobalMemoryStatusEx(c.byref(x));return x[2]>>20
print('MiB start',avail());assert avail()>330
d=pathlib.Path(__file__).parent;out=d.parents[1]/'outputs/CombatDirector01'
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def clamp(x):return min(1,max(0,x))
def mix(a,b,t):return tuple(x+t*(y-x) for x,y in zip(a,b))
def seg(a,b,c,d):
 u=sub(b,a);v=sub(d,c);w=sub(a,c)
 A=dot(u,u);B=dot(u,v);C=dot(v,v);D=dot(u,w);E=dot(v,w);den=A*C-B*B
 if A<1e-16:return math.dist(a,mix(c,d,clamp(E/C))) if C>1e-16 else math.dist(a,c)
 if C<1e-16:return math.dist(c,mix(a,b,clamp(-D/A)))
 s=clamp((B*E-C*D)/den) if den>1e-14 else 0
 t=clamp((B*s+E)/C);s=clamp((B*t-D)/A)
 return math.dist(mix(a,b,s),mix(c,d,t))
def array(path):
 f=open(d/path,'rb');assert f.read(8)==b'\x93NUMPY\x01\x00';f.read(int.from_bytes(f.read(2),'little'));return f
prims=[(0,1,.123),(1,1,.16),(2,2,.135),(3,3,.101),(4,4,.101),(3,13,.067),(4,5,.067),(5,6,.072),(13,14,.072),(6,6,.069),(14,14,.069),(7,8,.099),(10,11,.099),(8,9,.081),(11,12,.081)]
lengths=[(3,13,.326),(13,14,.344),(4,5,.32),(5,6,.32),(7,8,.468),(8,9,.46),(10,11,.468),(11,12,.46),(15,16,.928)]
def pts(raw,kind):
 v=list(struct.iter_unpack('<3'+kind,raw));return [v[:17],v[17:]]
def contacts(a,b):return [1000*(seg(*a[15:],*b[15:])-.064),1000*(seg(*b[15:],a[1],a[1])-.192)]
def measure(a,b):
 mins=[10.]*4
 for q,p in [(a,b),(b,a)]:
  for i,j,r in prims:
   if i!=1 or q is a:mins[0]=min(mins[0],seg(*q[15:],p[i],p[j])-r-.032)
   if i!=13 and i!=14:
    val=seg(*q[15:],q[i],q[j])-r-.032
    store('own_'+str(q is a)+'_'+str(i)+'_'+str(j),1000*val,idx)
    mins[1]=min(mins[1],val)
   if q is a:
    for k,l,h in prims:
     if min(p[k][0],p[l][0])-max(q[i][0],q[j][0])-r-h>mins[2]:continue
     mins[2]=min(mins[2],seg(q[i],q[j],p[k],p[l])-r-h)
  store("forearm_"+str(q is a),1000*(seg(*q[15:],q[13],mix(q[13],q[14],.62))-.072-.032),idx)
  store("shaft_front_"+str(q is a),1000*(seg(mix(q[14],q[16],.12/math.dist(q[14],q[16])),q[16],q[13],q[14])-.072-.032),idx)
  mins[3]=min(mins[3],math.dist(q[6],q[14])-.138)
 return [x*1000 for x in mins]
summary={};events=[];first={};contactids=[[],[]]
def store(k,v,i,func=min):
 if k not in summary or func(summary[k][0],v)!=summary[k][0]:summary[k]=[v,i]
def verify(p,label,i):
 if label not in first:first[label]=p
 for j,a in enumerate(p):
  for n in [9,12]:store(label+'_ankle_mm',1000*math.dist(a[n],first[label][j][n]),i,max)
  store(label+'_grip_mm',1000*math.dist(a[14],mix(a[15],a[16],.09/.60 if j==0 else .128/.928)),i,max)
  store(label+'_length_error_mm',1000*max(abs(math.dist(a[k],a[l])-(.60 if k==15 and j==0 else m)) for k,l,m in lengths),i,max)
  if i==960:store(label+'_return_mm',1000*max(map(math.dist,a,first[label][j])),i,max)
with array('poses.npy') as poses,open(d/'poses.bin','rb') as binary,open(out/'contacts.csv','w',newline='') as f:
 w=csv.writer(f);cols=['weapon_gap','counter_chest_gap','other_armor','own_armor_excluding_grip_arm','body_to_body','hands']
 w.writerow(['time_s']+[k+'_mm' for k in cols])
 for i in range(961):
  if i%120==0:assert avail()>290
  p=pts(poses.read(816),'d');verify(p,'pose',i)
  idx=i;gaps=contacts(*p)+measure(*p)
  for key,v in zip(cols,gaps):store(key,v,i)
  for j in range(2):
   if gaps[j]<.0001:contactids[j].append(i)
  w.writerow([i/240,*gaps])
  if i%4==0:
   r=pts(binary.read(408),'f');verify(r,'render',i)
   if i in (288,552):
    j=int(i>288);point=list(r[j][16]);point[0]+=.032*(1-2*j)
    events.append(dict(event=['parry','counter'][j],time_s=i/240,video_s=[i/240,4+i/120],frames_zero_based=[i//8,120+i//4],point_m=point,render_gap_mm=contacts(*r)[j]))
for e,ids in zip(events,contactids):
 e['first_s']=ids[0]/240;e['last_sample_s']=ids[-1]/240
 assert e['time_s']==e['first_s']
res=dict(samples=961,hz=240,events=events,extrema_mm_and_sample_index=summary)
print(res,avail());(out/'measurements.json').write_text(json.dumps(res,indent=2))
