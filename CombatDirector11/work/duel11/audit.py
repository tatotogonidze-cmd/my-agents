import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
p=np.fromfile(d/'arena.bin','<f4').reshape(-1,30,21,3).astype(float)
assert np.array_equal(p[:1081],np.fromfile(d/'opening.bin','<f4').reshape(-1,30,21,3))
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
 gap=n(p[:,i,16]-p[:,j,1])-[.16,.203,.168][b]-.013
 stats.append(dict(winner=i,loser=j,attack=['human','orc','dwarf'][a],target=['human','orc','dwarf'][b],block_s=f/60,finish_s=h/60,tip_error_mm=float(gap[h]*1000),chest_200ms_mm=float(n(p[h+12,j,1]-p[h,j,1])*1000),settled_hip_drop_mm=float((p[h,j,0,1]-p[-1,j,0,1])*1000),post_settle_motion_mm=float(n(p[h+61:,j]-p[-1,j]).max()*1000)))
print([round(x['post_settle_motion_mm'],3) for x in stats])
(out/'audit.json').write_text(json.dumps(dict(opening_match=True,length_variation_mm=v,results=stats),indent=2))