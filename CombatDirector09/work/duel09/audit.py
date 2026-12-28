import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sim import *
n=lambda x:np.linalg.norm(x,axis=-1)
P=np.load(d/'poses.npy');metrics=json.loads((out/'metrics.json').read_text())
full=[];R=[]
for i,p in enumerate(P):
 a,b=divmod(i,3);j=round(finish[a]*240);k=round(block[a]*240)
 ch=p[j,1,1];impact=p[j,0,16]+X*.013
 r=metrics[i]
 assert max(abs(r['events'][l][0]-v) for l,v in enumerate([block[a],finish[a]]))<1e-6
 assert r['other'][1]>0 and r['own'][1]>0 and r['swords_mm']>0
 peak=n(np.diff(p[:,:,[5,13,14,16]],axis=0)).max(axis=(0,1))*240
 print(i,peak.round(2),round(p[:,1,[8,11],1].min(),3))
 for dt in [0,.10,.20,.30,.45,.60,.8,1.]:
  q=p[j+round(dt*240),1]
  R.append([i,names[a],names[b],dt,*q[0],*q[1],*q[3]])
 full.append([i,names[a],names[b],round(3.4*i+block[a],5),round(3.4*i+finish[a],5),*p[k,0,16]+X*.013,*impact,n(impact-ch)*1000-rad[b]*1000])
with open(out/'responses.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('pair attacker defender elapsed_s hipX hipY hipZ chestX chestY chestZ shoulderX shoulderY shoulderZ'.split());w.writerows(R)
with open(out/'timeline.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('pair attacker defender shield_video_s finish_video_s shieldX shieldY shieldZ armorX armorY armorZ gap_mm'.split());w.writerows(full)
print('grip slip bone',*[max(r[k] for r in metrics) for k in ['grip_mm','slip_mm','bones_mm']])
print('min',min(r['other'][1] for r in metrics),min(r['own'][1] for r in metrics),min(r['swords_mm'] for r in metrics))
for i in range(3):
 print(names[i],[(q[1],round(q[5]*1000),round(q[8]*1000),round(q[11]*1000)) for q in R if q[2]==names[i] and q[3]==.20])
g=np.loadtxt(out/'contacts.csv',delimiter=',',skiprows=1).reshape(9,817,7)
with open(out/'clearance.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['pair','block_gap_mm','finish_gap_mm','shield_mid_recovery_mm','shield_gap_at_finish_mm','shield_render_mm','armor_render_mm'])
 F=np.fromfile(d/'poses.bin','<f4').reshape(9,205,2,17,3).astype(float)
 for i,q in enumerate(g):
  a,b=divmod(i,3);t=round(block[a]*240);h=round(finish[a]*240)
  r=F[i,t//4];s=F[i,h//4]
  assert sum(np.diff((q[:,2]<.0001).astype(int))==1)==1
  assert sum(np.diff((q[:,3]<.0001).astype(int))==1)==1
  w.writerow([i,q[t,2],q[h,3],q[(t+h)//2,2],q[h,2],1000*(r[1,6,0]-r[0,16,0]-.162),1000*(n(s[1,1]-s[0,16])-rad[b]-.013)])
x=np.loadtxt(out/'clearance.csv',delimiter=',',skiprows=1)
print('clearances',x[:,3:5].min(0),abs(x[:,5:]).max())