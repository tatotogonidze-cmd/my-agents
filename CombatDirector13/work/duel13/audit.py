import pathlib,sys,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
p=np.fromfile(d/'arena.bin','<f4').reshape(-1,30,21,3).astype(float)
assert np.isfinite(p).all()
assert np.array_equal(p[:1441],np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3)[:1441])
n=lambda x:np.linalg.norm(x,axis=-1)
races=json.loads((out/'roster.json').read_text())['race_by_id']
C=collections.Counter
live=set(range(30));deaths={};wins=C();zones=C();timeline=[]
events=np.loadtxt(out/'events.csv',delimiter=',',skiprows=1)
for row in csv.DictReader((out/'finals.csv').open()):
 g,i,j,k=map(int,[row[s] for s in ['group','winner','loser','finish60']])
 assert i in live and j in live and races[i]!=races[j]
 assert n(p[k+61:,j]-p[k+60,j]).max()<1e-5
 gap=n(p[k,i,16]-p[k,j,1])-[.16,.203,.168][races[j]]-.013
 assert abs(gap)<.0001
 live.remove(j);deaths[j]=k;wins[i]+=1;zones[g]+=1
 timeline.append([k/60,i,j,len(live),*[sum(races[v]==z for v in live) for z in range(3)]])
for t,g,i,j,k,J in events:
 assert round(t*60)<=min(deaths.get(i,len(p)),deaths.get(j,len(p)))
assert len(set(races[i] for i in live))==1
assert set(events[:,2])|set(events[:,3])==set(range(30))
metrics=json.loads((out/'metrics.json').read_text())
assert len(events)==metrics['confirmed'] and not metrics['extra']
bones=[(0,1),(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12),(14,16)]
variation=max(float(np.ptp(n(p[:,:,i]-p[:,:,j]),axis=0).max()*1000) for i,j in bones)
summary=dict(survivors=sorted(live),wins=wins,repeat_winners=sum(v>1 for v in wins.values()),sector_totals=zones,types=C(map(int,events[:,4])),late_actions_by_losers=0,variation_mm=variation,samples=len(p),max_support_and_grip_mm=np.max(list(metrics['feet_and_grip_mm'].values()),axis=0).tolist())
print(summary)
with open(out/'remaining.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('seconds winner loser alive human orc dwarf'.split());w.writerows(timeline)
(out/'audit.json').write_text(json.dumps(summary,indent=2))