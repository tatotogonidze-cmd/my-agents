from pathlib import Path
import csv,json,itertools
d=Path(__file__).resolve().parents[2]/'outputs/CombatDirector06'
rows=[list(map(float,v)) for v in list(csv.reader(open(d/'events.csv')))[1:]]
metrics=json.loads((d/'metrics.json').read_text())
assert metrics['confirmed']==len(rows) and not metrics['extra']
chains=[];replies=[]
for g in [0,2,3,4,6,7,8]:
 r=[e for e in rows if e[1]==g]
 for key,group in itertools.groupby(r,key=lambda e:e[2:5]):
  a=list(group)
  if len(a)>1 and key[2]==1:
   assert all(.4<b[0]-a0[0]<.75 for a0,b in zip(a,a[1:]))
   chains.append([int(g),int(key[0]),[e[0] for e in a]])
 for x,y in zip(r,r[1:]):
  if x[4]==y[4]==2 and x[2]==y[3] and x[3]==y[2] and y[0]-x[0]<.8:
   replies.append([g,x[0],y[0],y[0]-x[0]])
info=dict(doubles=sum(len(c[2])==2 for c in chains),triples=sum(len(c[2])==3 for c in chains),counters=len(replies),contact_frames=len(set(e[0] for e in rows)),shield=sum(e[4]==1 for e in rows),sword=sum(e[4]==2 for e in rows))
print(info)
(d/'combinations.json').write_text(json.dumps(dict(summary=info,chains=chains,replies=replies),indent=2))