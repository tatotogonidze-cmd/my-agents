import pathlib,sys,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
from brain import decide
p=np.load(d/'arena.npy')
n=lambda u:np.linalg.norm(u,axis=-1)
result={}
for name in ['decisions','low_energy']:
 rows=json.loads((out/(name+'.json')).read_text())
 actors={r[k] for r in rows for k in ['attacker','defender']}
 res=dict(actors=len(actors),choices=len(rows),defense=dict(collections.Counter(r['defense'] for r in rows)),attacks=dict(collections.Counter(r['attack'] for r in rows)),extra_swings=sum('follow' in r for r in rows))
 result[name]=res
for j in (5,13,16):
 speed=n(np.diff(p[:,:,j],axis=0))*60
 print('peak',j,speed.max(),np.unravel_index(speed.argmax(),speed.shape))
result['max_length_variation_mm']=1000*max(np.ptp(n(p[:,:,i]-p[:,:,j]),axis=0).max() for i,j in [(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12),(14,16)])
result['airborne_actors']=int(((p[:,:,9,1]>.1)&(p[:,:,12,1]>.1)).any(0).sum())
result['contacts']=dict(collections.Counter('shield' if e[4]==1 else 'blade' for e in np.loadtxt(out/'events.csv',delimiter=',',skiprows=1)))
print(result)
(out/'summary.json').write_text(json.dumps(result,indent=2))