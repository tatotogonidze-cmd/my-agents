import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
import random
info=json.loads((out/'roster.json').read_text())
races=info['race_by_id'];guards=info['guards']
history=json.loads((out/'decisions.json').read_text())
moves=json.loads((out/'moves.json').read_text())
opening=np.loadtxt(out/'opening.csv',delimiter=',',skiprows=1)
def choose(raw,load=1.,seed=737,blocked=()):
 rng=random.Random(seed)
 nerve=[rng.uniform(.67,1.24) for i in range(30)]
 teams={int(i):g for i,(g,k) in json.loads((out/'initial.json').read_text()).items()}
 meter=np.zeros(30);result={};trace=[]
 last=np.full(30,-1000);stamina=np.ones(30);strain=np.zeros(30);edge=np.zeros((30,30))
 for tick in range(0,1441,6):
  stamina=np.minimum(1,stamina+.015);edge*=.966
  for m in moves:
   if tick-6<m['arrive']*2<=tick:teams[m['id']]=m['to'][0]
  for row in history:
   if tick-6<row['frame']*2<=tick and row['group'] not in result:
    i,j=row['attacker'],row['defender']
    stamina[i]=max(.12,row['energy'][0]-.38);stamina[j]=max(.1,row['energy'][1]-.19)
    if row['defense']=='evade':edge[j,i]+=1.8
  for t,g,i,j,kind,J in opening:
   if not tick-6<round(t*60)<=tick or g in result:continue
   i,j=int(i),int(j);last[i]=last[j]=tick
   strain[j]+=J*load/100;strain[i]+=.042*load
   edge[i,j]+=2.35 if i in guards else .38
   if i in guards:stamina[i]=max(.15,stamina[i]-.16);stamina[j]=max(.1,stamina[j]-.18)
  for g,guard in enumerate(guards):
   if g in result:continue
   ids=[guard]+[i for i in teams if teams[i]==g]
   if tick<max(m['arrive']*2 for m in moves)+6:continue
   frame=raw[min(tick,1080)]
   # Reserve an exchange only after the local fighters have returned to a planted stance.
   ready=(tick-max(last[ids])>=54 and np.max(frame[ids][:,[9,12],1])<.09501 and np.max(np.abs(frame[ids,20,1]-1))<.001)
   # Avoid interrupting an already queued attack or evade.
   if any(r['group']==g and r['frame']*2-54<=tick<=max(r['frame'],r.get('reply',0),r.get('follow',0))*2+51 for r in history):ready=False
   offers=[]
   for i in ids:
    options=[]
    for j in ids:
     if (i,j) in blocked or i==j or races[i]==races[j] or guard not in (i,j):continue
     v=(frame[j,0]-frame[i,0]).astype(float)*[1,0,1];dist=length(v)
     if dist>2.65:continue
     exposure=(1+np.dot(frame[j,17],unit(v)))/2
     risk=.065*(len(ids)-2) if i==guard else 0.
     value=.42*stamina[i]+.34*min(1.6,strain[j])+.41*(1-stamina[j])+.65*edge[i,j]+.26*exposure-.28*(dist-2)-risk
     options.append((float(value),j,float(dist)))
    if not options:continue
    score,j,dist=max(options)
    meter[i]=max(0,meter[i]+.1*nerve[i]*(score-.49)) if ready else meter[i]*.94
    trace.append(dict(t=tick/60,group=g,actor=i,target=j,ready=bool(ready),score=score,initiative=nerve[i],energy=stamina[i],target_strain=strain[j],momentum=edge[i,j],distance=dist,meter=meter[i],options=options))
    if meter[i]>=1.18 and ready:offers.append((meter[i],i,j))
   if offers:
    _,i,j=max(offers);result[g]=(tick,i,j)
 return result,trace
def run(raw):
 res,trace=choose(raw);same=choose(raw)[0]
 assert same==res
 variants={'normal':res,'half_load':choose(raw,.5)[0],'new_temperaments':choose(raw,1,938)[0],'no_load':choose(raw,0)[0]}
 # Counterfactual: the original targets are out of reach of the three countering guards.
 blocked={(i,j) for t,i,j in res.values() if i in guards}
 variants['closed_lanes']=choose(raw,blocked=blocked)[0]
 print(variants)
 (out/'control.json').write_text(json.dumps(variants,indent=2))
 with open(out/'policy.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(trace[0]));w.writeheader();w.writerows(trace)
 return res
if __name__=='__main__':run(np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3))