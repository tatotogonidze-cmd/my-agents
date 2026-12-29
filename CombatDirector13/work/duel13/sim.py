import pathlib,sys,random
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from walk import *
raw=np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3)
P=np.empty((7201,30,21,3))
P[:1441]=raw[:1441];P[1441:]=P[1440]
events=np.loadtxt(d/'events.csv',delimiter=',',skiprows=1).tolist()
rows=[[int(x) if k<8 else float(x) for k,x in enumerate(row)] for row in list(csv.reader((d/'finals.csv').open()))[1:]]
centres=[ground(raw[0,i]) for i in guards]
alive=set(range(30))-{r[2] for r in rows}
rng=random.Random(737);nerve=[rng.uniform(.67,1.24) for _ in range(30)]
cool=[1440+12*round((1.25-x)*8) for x in nerve]
energy=[.94]*30;wins=[0]*30
for r in rows:wins[r[1]]+=1;energy[r[1]]=.62
plan=[];lanes=[]
def segment(A,B,Q):
 d=B-A;return length(Q-A-d*min(1,max(0,((Q-A)@d)/max(d@d,1e-9))))
def power(i,j,F):
 return .55*energy[i]+.28*nerve[i]+.075*(i in guards)+.14*(P[t,i,17]@F)+.05*min(2,wins[i])+.075*(1-energy[j])
for t in range(1440,6601,12):
 if len({races[i] for i in alive})==1:break
 lanes=[x for x in lanes if x[0]>t]
 free=sorted(i for i in alive if cool[i]<=t)
 if t<1500 and len(free)<2:continue
 for i in free:energy[i]=min(1,energy[i]+.022)
 loc={i:ground(P[t,i]) for i in free}
 offers=[]
 for i in free:
  for j in free:
   if races[i]==races[j]:continue
   A,B=loc[i],loc[j];D=unit(B-A);dist=length(B-A)
   if any(segment(A,B,ground(P[t,k]))<1.36 for k in alive if k not in free and t<1500):continue
   if any(segment(A,B,loc[k])<1.35 for k in free if k not in (i,j)):continue
   value=power(i,j,D)+.5*(1-energy[j])-.39*dist
   offers.append((value,i,j))
 reserved=set()
 for score,x,y in sorted(offers,reverse=True):
  if x in reserved or y in reserved:continue
  A,B=loc[x],loc[y];D=unit(B-A);dist=length(B-A)
  if any(min(segment(C,E,A+(B-A)*v) for v in np.linspace(0,1,14))<1.66 for _,C,E in lanes):continue
  i,j=x,y
  px,py=power(i,j,D),power(j,i,-D)
  if py>px:i,j=j,i;D=-D
  M=(A+B)*.5;span=1.748-blade[races[i]]+.7
  O=M+D*span*.5
  g=min(range(9),key=lambda h:length(M-centres[h]))
  steps=6+math.ceil(max(0,dist-span)/.87)
  tick=t+12*steps
  walk(P,i,t,tick,O-D*span,D);walk(P,j,t,tick,O,-D)
  fh=fight(P,events,rows,g,i,j,D,O,tick)
  for u in (i,j):P[fh+61:,u]=P[fh+60,u]
  cool[i]=fh+84;alive.remove(j);reserved.update([i,j])
  lanes.append((fh+84,A,B))
  plan.append([t/60,g,x,y,score,px,py,i,j,tick/60,fh/60,dist])
  wins[i]+=1;energy[i]=max(.31,energy[i]-.27-.024*dist)
else:raise ValueError(('stuck',alive))
print('survivors',alive,'race',[races[i] for i in alive],len(rows),'overreach',len(log),max(log,default=0),set(x[1] for x in log))
print([(r[0],r[7],r[8],round(r[10],2)) for r in plan])
last=max(r[7] for r in rows)+160
# Resting stance. Keep both feet planted and settle before each new pursuit.
for id in range(30):
 lo=1440
 for start,end in [(round(q[0]*60),round(q[10]*60)+60) for q in plan if id in q[7:9]]+[(last,-1)]:
  if id not in alive and not any(id==q[8] and q[0]*60>=lo-1 for q in plan):break
  a=P[lo,id].copy()
  for k in range(lo+1,start):
   s=(k-lo)/60;w=ease(0,.35,s)*ease(0,.35,(start-k)/60)
   p=P[k,id];p[:17,1]+=.009*w*math.sin(s*3.8+id);p[[9,12]]=a[[9,12]]
   lift=ease(last-145,last-75,k) if id in alive else 0
   p[14]+=(.34*Y+.08*p[17])*lift
   u=unit(a[16]-a[14]+Y*(.2*w*math.sin(3*s+id)+lift))
   p[15]=p[14]-.041*u;p[16]=p[14]+.7*u
   solve(p,a,id)
  lo=end
assert not log, max(log,default=0)
P[:last].astype('<f4').tofile(d/'arena.bin')
np.savetxt(out/'events.csv',sorted(events),delimiter=',',header='time_s,group,attacker,defender,block_type,impulse_Ns',comments='')
for name,header,data in [('finals','group winner loser raceW raceL start60 block60 finish60 x y z dx dy dz',sorted(rows,key=lambda x:x[7])),('pursuit','departure_s sector actor target bid actor_power target_power winner loser duel_s finish_s distance_m',plan)]:
 with open(out/(name+'.csv'),'w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(data)