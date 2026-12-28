import pathlib,sys,json,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from brain import *
p=np.load(d/'arena.npy')
moves=json.loads((out/'moves.json').read_text())
log=json.loads((out/'decisions.json').read_text())
ev=np.loadtxt(out/'events.csv',delimiter=',',skiprows=1)
n=lambda x:np.linalg.norm(x,axis=-1)
for j in [0,5,9,12,13,14,16]:
 v=n(np.diff(p[:,:,j],axis=0))*60
 print('speed',j,v.max(),np.unravel_index(v.argmax(),v.shape))
for m in moves:
 i=m['id'];a=m['depart']*2;b=m['arrive']*2
 before=[e[0] for e in ev if e[2]==i and e[3]==m['old'] and e[0]<a/60]
 after=[e[0] for e in ev if e[2]==i and e[3]==m['new'] and e[0]>b/60]
 m['old_contact']=max(before,default=None);m['new_contact']=min(after,default=None)
 m['during']=len([e for e in ev if i in e[2:4] and a/60<e[0]<b/60])
 m['walk_peak_m_s']=float(n(np.diff(p[a:b+1,i,0],axis=0)).max()*60)
 m['end_error_mm']=float(n(p[b,i,[9,12]].mean(0)-pos(*m['to'])-Y*.095)*1000)
 print(i,m['old_contact'],a/60,b/60,m['new_contact'],m['during'],round(m['walk_peak_m_s'],2),m['end_error_mm'])
report={}
for enabled in [False,True]:
 initial,choices,changes=run(enabled)
 groups=[s-1 for s in sizes]
 ids=collections.defaultdict(set)
 for r in choices:
  ids[r['attacker']].add(r['defender']);ids[r['defender']].add(r['attacker'])
 for m in changes:
  groups[m['from'][0]]-=1;groups[m['to'][0]]+=1
  assert 1<=min(groups)<=max(groups)<=4
 report[str(enabled)]=dict(changes=len(changes),fighters=len(set(m['id'] for m in changes)),unique_pairs=len(set((r['attacker'],r['defender']) for r in choices)),targets={k:sorted(v) for k,v in ids.items()},end=groups)
 print(enabled,len(changes),report[str(enabled)]['unique_pairs'],groups)
 if enabled:assert choices==log
report['moves']=moves
report['variation_mm']=1000*max(np.ptp(n(p[:,:,i]-p[:,:,j]),axis=0).max() for i,j in [(3,13),(13,14),(4,5),(5,6),(7,8),(8,9),(10,11),(11,12),(14,16)])
print(report['variation_mm'])
(out/'audit.json').write_text(json.dumps(report,indent=2))
metrics=json.loads((out/'metrics.json').read_text())
assert metrics['confirmed']==len(ev) and metrics['extra']==0
with open(out/'transfers.csv','w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['fighter','from_group','to_group','depart_s','arrive_s','first_new_contact_s','distance_m','crowding','fatigue','opening','distance_cost','preference_and_wait','score'])
 for m in moves:
  assert m['during']==0 and m['new_contact'] is not None and m['end_error_mm']<.1
  w=m['terms']
  writer.writerow([m['id'],chr(65+m['from'][0]),chr(65+m['to'][0]),round(m['depart']/30,3),round(m['arrive']/30,3),round(m['new_contact'],3),round(m['distance_m'],3),*[round(v,3) for v in w.values()],round(m['gain']-sum(w.values())+2*w['distance_cost'],3),round(m['gain'],3)])
