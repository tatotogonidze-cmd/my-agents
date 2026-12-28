import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from finish import *
info=json.loads((out/'roster.json').read_text());races=info['race_by_id']
guards=info['guards']
raw=np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3)
import policy
choices=policy.run(raw)
P=np.concatenate([raw,np.repeat(raw[-1:],660,axis=0)]).astype(float)
events=np.loadtxt(out/'opening.csv',delimiter=',',skiprows=1).tolist()
log=[];rows=[]
def blend(a,b,k):return (1-k)*a+b*k
def solve(p,q,i):
 r=races[i]
 for a,b,c in [(7,8,9),(10,11,12),(3,13,14),(4,5,6)]:
  L=info['segment_lengths_m'][str(b)][r]
  v=p[c]-p[a];ex=length(v)-2*L
  if ex>1e-6:log.append((ex,i,b,k))
  p[b]=arm(p[a],p[c],q[b]-(q[a]+q[c])/2,L,L,[])
for id in range(30):
 a=P[1080,id]
 for k in range(1081,len(P)):
  t=(k-1080)/60
  p=P[k,id];s=ease(0,.56,t)
  p[:17,1]+=.009*s*math.sin(3*t+id)
  p[[9,12]]=a[[9,12]]
  u=unit(a[16]-a[14]+s*(.22+.16*math.sin(t*3+id))*Y)
  p[15]=p[14]-.041*u;p[16]=p[14]+.7*u
  solve(p,a,id)
for g,(tick,i,j) in choices.items():
 counter=i in guards
 A,B=races[i],races[j]
 skip=round(60*block[A])+28 if counter else 0
 start=tick+60-skip
 O=P[tick,guards[g],[9,12]].mean(0)*[1,0,1]
 D=unit((P[tick,j,[9,12]].mean(0)-P[tick,i,[9,12]].mean(0))*[1,0,1])
 if counter:O+=D*(1.748-blade[A]+.7)
 W=np.stack([D,Y,np.cross(D,Y)])
 bh=start+round(60*block[A]);fh=start+round(60*finish[A])
 rows.append([g,i,j,A,B,tick+60,-1 if counter else bh,fh,*O,*D])
 for f,typ in ([(fh,3)] if counter else [(bh,1),(fh,3)]):events.append([f/60,g,i,j,typ,0])
 for k in range(tick+1,len(P)):
  t=(k-start)/60
  motion,_=pose(A,B,max(skip/60,t))
  s=ease(-1,0,t-skip/60)
  for n,id in enumerate((i,j)):
   q=motion[n].copy();r=races[id];a=P[tick,id]
   if n:q[:,2]*=-1
   q=(q-.874*X)@W+O
   u=unit(q[16]-q[14])
   if not n:
    q[:15]+=D*(blade[A]-.7)
    q[14]+=(u-D)*(blade[A]-.7)
   target=np.vstack([q,[(1-2*n)*D,a[18],(-D if n else D) if id in guards else Y*0,Y]])
   p=blend(a,target,s)
   for m in [17,18,19,20]:p[m]=unit(p[m])
   p[0]=blend(a[0],q[0],s)
   up=unit(p[1]-p[0])
   p[1]=p[0]+up*length(a[1]-a[0])
   p[2]=p[1]+up*.30+p[17]*.025
   if not n:
    # Match the actual arena chest centre and armour radius during the thrust.
    tilt=[.052,.154,.065][B]
    diff=([.48,.528,.423][B]-(.034 if counter else 0)-trunk[B])*(Y*math.cos(tilt)-D*math.sin(tilt))
    p[14]+=(diff-D*([.16,.203,.168][B]-rad[B]))*(ease(finish[A]-.39,finish[A]-.145,t)-ease(finish[A]+.06,finish[A]+.58,t))
   else:
    diff=p[1]-blend(a[1],q[1],s)
    p[14]+=diff
    p[6]+=.075*W[2]*ease(block[A]+.18,block[A]+.58,t)
   if counter and not n:p[6]-=W[2]*.17*s
   v=unit(p[3]-p[4])*length(a[3]-a[4])/2
   p[3]=p[1]+.055*up+v;p[4]=p[3]-2*v
   for m,z in [(7,1),(10,-1)]:
    p[m]=p[0]+a[m]-a[0]
    w=0 if id in guards else ease(-1 if z==1 else -.50,-.50 if z==1 else 0,t-skip/60)
    p[m+2]=blend(a[m+2],q[m+2],w)+Y*(.08*math.sin(math.pi*w))
   for m in [7,10]:
    L=info['segment_lengths_m'][str(m+1)][r]
    v=p[m]-p[m+2];v[1]=0
    delta=max(0,p[m,1]-p[m+2,1]-math.sqrt((2*L-.001)**2-v@v))
    p[[0,1,2,3,4,7,10],1]-=delta
   u=unit(blend(unit(a[16]-a[14]),u,s))
   p[15]=p[14]-.041*u;p[16]=p[14]+.7*u
   solve(p,blend(a,target,s),id)
   P[k,id]=p
print('overreach',[(i,b,max(z for z in log if z[1:3]==(i,b))) for i,b in sorted(set(z[1:3] for z in log))])
P.astype('<f4').tofile(d/'arena.bin')
np.savetxt(out/'events.csv',sorted(events),delimiter=',',header='time_s,group,attacker,defender,block_type,impulse_Ns',comments='')
with open(out/'finals.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('group winner loser raceW raceL start60 block60 finish60 x y z dx dy dz'.split());w.writerows(rows)