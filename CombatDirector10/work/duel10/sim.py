import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from actions import *
from brain import *
from travel import walk
from stunt import stunt,rebound
initial,history,transfers=run()
control=run(False)[1]
reach=[];ev=[]
def build(g,N):
 yaw0=yaw[g];m=hd(yaw0);O=center(g)
 ang=angles
 dirs=[hd(yaw0+math.radians(k)) for k in ang]
 events=[];moves={};replies={};chains=[];owner={}
 for r in history:
  if r['group']!=g:continue
  h=r['frame']/30;idx=r['slot'];y=r['y']
  owner[h]=r['attacker']
  events.append((h,idx,r['side'],y,r['v']))
  moves[h]=(r['attack'],r['defense'])
  if 'reply' in r:replies[h]=(r['reply']/30,idx)
  if 'follow' in r:
   h2=r['follow']/30;owner[h2]=owner[h];moves[h2]=('follow','block')
   chains.append((h,h2,idx,y,1.27));events.append((h2,idx,1,1.27,2.45))
 def interp(t,opt,field,default):
  E=[e for e in events if opt in [0,e[2]]]
  k=[(0,default)]
  for e in E:
   val=field(e);k.extend([(e[0]-.10,val),((replies[e[0]][0]+.06 if e[0] in replies else e[0]+.105),val)])
  k.append((18.45,default))
  return keys(t,*k)
 def direction(e):return math.radians(ang[e[1]])
 def turn(e):return direction(e)+(.56 if e[2]==1 else -.53)
 # Two independent damped compliant grips. Contact speeds from incoming geometry at 240 Hz.
 recoil=np.zeros((4321,2));body=recoil.copy()
 for h,idx,typ,y,v in events:
  if moves[h][1]=='evade':continue
  args=(typ,h,y,v)
  r0=strike(h-DT,*args);r1=strike(h,*args)
  speed=(r0[0]-r1[0] if typ==1 else r0[2]-r1[2])/DT
  for h0,h1,s0,y0,y1 in chains:
   if h1==h and s0==idx:
    u=DT/(h1-h0);bend=4*u*(1-u)
    speed=(.303*bend+.7*(1-math.cos(.61*bend)))/DT
  mass,K,C=(8,1350,104) if typ==1 else (5,1040,78)
  J=1.22*speed/(1/[6,8,5][races[owner[h]]]+1/mass)
  ev.append([h,g,owner[h],int(starts[g]),typ,J])
  x=b=w=0.;vel=J/mass
  for j in range(round(h*240),min(round(h*240)+310,4321)):
   fade=1-ease(.33,.49,j/240-h)
   recoil[j,typ-1]+=x*fade;body[j,typ-1]+=b*fade
   force=K*(x-b)+C*(vel-w)
   vel-=DT*force/mass;w+=DT*(force-2150*b-378*w)/38
   x+=DT*vel;b+=DT*w
 counterMotion=np.zeros((4321,2))
 for hh,(when,slot) in replies.items():
  J=1.22*(1.50*math.exp(-6*DT))/(1/[6,8,5][races[starts[g]]]+1/5)
  ev.append([when,g,int(starts[g]),owner[hh],2,J])
  x=b=w=0.;vel=J/5
  for j in range(round(when*240),min(4321,round(when*240)+120)):
   counterMotion[j]=[x,b]
   force=1040*(x-b)+78*(vel-w)
   vel-=DT*force/5;w+=DT*(force-2150*b-378*w)/38
   x+=DT*vel;b+=DT*w
 R=[]
 for frame in range(1081):
  t=frame/60;x,a=recoil[frame*4];b,c=body[frame*4]
  f=hd(yaw0+interp(t,0,turn,0))
  ns=hd(yaw0+interp(t,1,direction,-.67));n2=hd(yaw0+interp(t,2,direction,.68))
  shY=interp(t,1,lambda e:e[3]-.025,1.23)
  swY=interp(t,2,lambda e:e[3],1.42)
  lift=max([0.]+[ease(e[0]-.55,e[0]-.05,t)-ease(e[0]+.08,e[0]+.67,t) for e in events if e[2]==2])
  response=0
  for hh,(when,slot) in replies.items():
   if hh<t<when+.50:
    response=ease(hh+.045,when-.04,t)-ease(when+.04,when+.50,t)
    break
  evade=max([0.]+[ease(e[0]-.37,e[0]-.02,t)-ease(e[0]+.05,e[0]+.5,t) for e in events if moves[e[0]][1]=='evade'])
  actors=[]
  for i in range(N):
   if not i:
    feet=m;front=f;anchor=O
    hip=O+Y*(.836-.45*b+.012*math.sin(t*5+g))-ns*(.57*b)-side(n2)*.68*c
    tilt=.04-b*1.7+c*1.32+.163*response-.34*evade
    hip+=response*front*.082
    left=O+ns*(.442-x-.094*evade)+Y*shY-side(ns)*.105
    hand=O+n2*(.34+.18*lift-.144*evade)+Y*(1.239+(swY-1.639)*lift)-side(n2)*(.115*lift-.093*(1-lift)+a-.15*evade)
    hand+=(1-lift)*(.31*f+.392*side(f)-n2*.34-side(n2)*.093)
    u=unit(n2*(.15+.45*lift)+Y*(1-.20*lift))
    if response:
     # Slide toward the opponent's raised sword and follow the contact with recovery.
     axis=dirs[slot];lat=side(axis);rr=t-when
     off=.168-1.50*abs(rr)*math.exp(-abs(rr)*6)
     hand=hand*(1-response)+response*(O+axis*(.627-.143*(1-ease(-.28,0,rr)+ease(.01,.24,rr)))+Y*1.397-lat*off)
     u=unit(u*(1-response)+response*axis)
   else:
    front=feet=-dirs[i-1]
    h,idx,typ,y,v=min([e for e in events if e[1]==i-1] or [(100,i-1,1,1.38,2.45)],key=lambda e:abs(e[0]-t))
    r=t-h;ra,hy,hz,q,l,wind=strike(t,typ,h,y,v)
    if typ==2 and r<-.38:hz=keys(r,(-.87,.365),(-.38,.321))
    for t0,t1,slot2,y0,y1 in chains:
     if i-1==slot2 and t0<=t<=t1:
      p=(t-t0)/(t1-t0);curl=4*p*(1-p)
      ra=1.304+.303*curl
      hy=y0+(y1-y0)*ease(0,1,p)+.09*curl
      hz=.141+.185*curl
      q=.61*curl
      l=1-.64*curl;wind=0.;r=0.
    if h in replies and t>=h:
     end=replies[h][0]
     r=(t-h)*.24/(end-h) if t<end else .24+(t-end)
     l=1-.36*ease(h,end,t)-.64*ease(end,end+.46,t)
     if t>end:
      ra,hy,hz,q,_,wind=strike(h+r,typ,h,y,v)
    anchor=O-front*2.025
    idle=(1-l)*math.sin(t*(3+i*.5)+i+2*g)
    stride=.215*(1-ease(-.81,-.19,r)+ease(.24,.83,r))
    hip=anchor+(.116*l-.046*wind-stride+.026*idle)*front+(.837-.062*l+.017*idle)*Y
    tilt=.05+.18*l-.092*wind
    hand=O-front*(ra+stride)+Y*(hy+.039*idle)+side(front)*hz
    q+=.18*idle*(1-ease(-.52,-.08,r)+ease(.22,.65,r))
    if h in owner:q+=[-.10,(-.34 if typ==2 else -.16),-.48][races[owner[h]]]*wind
    if h in owner and typ==2 and races[owner[h]]==1:hand-=side(front)*(.105*wind)
    u=math.cos(q)*front+math.sin(q)*Y
    if response and i==slot+1:
     rr=t-when
     retreat,torso=counterMotion[frame*4]
     parry=O-front*(1.402+retreat)+Y*1.066+side(front)*(.194+retreat)
     hand=hand*(1-response)+parry*response
     u=unit(u*(1-response)+response*(.59*front+.8074*Y))
     tilt-=torso*7.3*response
   up=Y*math.cos(tilt)+front*math.sin(tilt);z=side(front)
   chest=hip+up*(.48 if not i else .446);head=chest+.30*up+.025*front
   sh=chest+.055*up+.207*z;off=sh-.414*z
   if i:left=chest+.285*front-.232*z-.018*Y
   le=arm(off,left,-Y-.81*z-.26*front,.322,.338,reach)
   re=arm(sh,hand,z-(1.04 if not i else .32)*Y-(.85 if not i else .27)*front,.33,.348,reach)
   legs=[]
   for sign in (1,-1):
    lat=side(feet);top=hip+.103*sign*lat
    foot=anchor+.095*Y+sign*((.145 if not i else .285)*feet+(.311 if not i else .20)*lat)
    if i:
     move=ease(-.82 if sign==1 else -.50,-.53 if sign==1 else -.21,r)-ease(.54 if sign==1 else .22,.83 if sign==1 else .51,r)
     foot+=-.215*(1-move)*feet+.064*math.sin(math.pi*move)*Y
    knee=arm(top,foot,feet+.37*sign*lat,.47,.465,reach)
    legs.extend([top,knee,foot])
   row=[hip,chest,head,sh,off,le,left,*legs,re,hand,hand-.055*u,hand+.7*u,front,feet,ns if not i else Y*0,Y]
   row=stunt(row,*moves.get(h,("drive","block")),t-h,l,i,reach) if i else np.array(row)
   for hit,(reply,target) in replies.items():
    if not i and g%2==0: row=rebound(row,t-reply,'riposte',reach)
    if i==target+1: row=rebound(row,t-reply,'rebound',reach)
   actors.append(row)
  R.append(actors)
 return np.array(R)
slots=np.stack([build(g,5) for g in range(9)])
P=np.zeros((1081,30,21,3))
for g,id in enumerate(starts):P[:,id]=slots[g,:,0]
for id,(g,k) in initial.items():
 start=0
 for m in transfers:
  if m['id']!=id:continue
  a=m['depart']*2;b=m['arrive']*2
  P[start:a,id]=slots[g,start:a,k+1]
  g2,k2=m['to']
  P[a:b+1,id]=walk(slots[g,a,k+1],slots[g2,b,k2+1],m['steps'],reach)
  start=b+1;g,k=g2,k2
 P[start:,id]=slots[g,start:,k+1]
np.save(d/'raw.npy',P)
from morph import adapt
adapt(P,ev,races,starts)
print(P.shape,max(reach),len(ev))
for file,obj in [('decisions',history),('moves',transfers),('fixed_control',control),('initial',initial)]:
 (out/(file+'.json')).write_text(json.dumps(obj,indent=2))
with open(out/'moves.csv','w',newline='') as file:
 for m in transfers:csv.writer(file).writerow([m[k] for k in ['id','depart','arrive','old','new']])
np.save(d/'arena.npy',P);P.astype('<f4').tofile(d/'arena.bin')
np.savetxt(out/'events.csv',sorted(ev),delimiter=',',header='time_s,group,attacker,defender,block_type,impulse_Ns',comments='')
