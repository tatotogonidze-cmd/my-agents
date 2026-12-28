import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
p=np.fromfile(d/'arena.bin','<f4').reshape(-1,30,21,3).astype(float)
res=json.loads((out/'control.json').read_text())['normal']
cut=min(x[0] for x in res.values())
assert np.array_equal(p[:cut+1],np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3)[:cut+1])
trace=list(csv.DictReader((out/'policy.csv').open()))
assert len(set(int(x['actor']) for x in trace))==30
assert len(set(i for t,i,j in res.values())|set(j for t,i,j in res.values()))==2*len(res)
metrics=json.loads((out/'metrics.json').read_text())
assert metrics['extra']==0 and metrics['confirmed']==len(list(csv.DictReader((out/'events.csv').open())))
keys=[]
for g,(t,i,j) in res.items():
 x=next(x for x in trace if float(x['t'])==t/60 and int(x['actor'])==i)
 assert int(x['target'])==j and float(x['meter'])>=1.18
 keys.append(x)
with open(out/'choices.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys[0]);w.writeheader();w.writerows(keys)
n=lambda v:np.linalg.norm(v,axis=-1)
for j in range(21):
 v=n(np.diff(p[1080:,:,j],axis=0))*60
 t,i=np.unravel_index(v.argmax(),v.shape)
 print(j,round(v.max(),2),int(i),round(18+t/60,3))
v={(str(i)+'-'+str(j)):float(np.ptp(n(p[:,:,i]-p[:,:,j]),axis=0).max()*1000) for i,j in [(0,1),(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12),(14,16)]}
print(v)
print('min knee',p[1080:,:,[8,11],1].min())
stats=[]
for row in csv.DictReader((out/'finals.csv').open()):
 i,j,a,b,f,h=map(int,[row[k] for k in 'winner loser raceW raceL block60 finish60'.split()])
 assert res[row['group']]==[int(row['start60'])-60,i,j]
 gap=n(p[:,i,16]-p[:,j,1])-[.16,.203,.168][b]-.013
 stats.append(dict(winner=i,loser=j,attack=['human','orc','dwarf'][a],target=['human','orc','dwarf'][b],block_s=f/60 if f>0 else None,finish_s=h/60,tip_error_mm=float(gap[h]*1000),chest_200ms_mm=float(n(p[h+12,j,1]-p[h,j,1])*1000),settled_hip_drop_mm=float((p[h,j,0,1]-p[-1,j,0,1])*1000),post_settle_motion_mm=float(n(p[h+61:,j]-p[-1,j]).max()*1000)))
print([round(x['post_settle_motion_mm'],3) for x in stats])
(out/'audit.json').write_text(json.dumps(dict(matched_through_s=cut/60,length_variation_mm=v,results=stats),indent=2))