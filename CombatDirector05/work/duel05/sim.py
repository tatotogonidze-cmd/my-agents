import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from actions import *
sizes=[5,2,3,3,4,2,3,5,3]
starts=np.cumsum([0]+sizes[:-1])
yaw=[.11,1.02,-.51,-1.52,-.03,-1.1,.43,3.34,-.37]
centers=[(-4.95,5.84),(-4.12,.14),(-4.78,-5.78),(.82,5.67),(-.52,-.18),(.21,-5.79),(3.79,5.95),(5.18,-.46),(3.8,-5.65)]
def hd(a):return V(math.cos(a),0,math.sin(a))
def side(u):return V(-u[2],0,u[0])
reach=[];ev=[];duel=np.load(d/'pair.npy')
def build(g,N):
 yaw0=yaw[g];m=hd(yaw0);O=V(centers[g][0],0,centers[g][1])
 M=np.stack([m,Y,side(m)])
 if N==2:
  phase=48 if g==1 else 93
  for t,i in [(1.8,1),(4.2,0),(5.3,1)]:
   for k in [0,7]:
    tt=t-phase/60+k
    if 0<=tt<8:ev.append([tt,g,int(starts[g]+i),int(starts[g]+1-i),1,0])
  a=duel[((np.arange(481)+phase)%420)*4]@M+O
  r=np.zeros((481,2,20,3));r[:,:,:17]=a
  for i in [0,1]:r[:,i,17:]=m*(1-2*i)
  return r
 ang={5:[-78,-26,26,78],4:[-64,-12,51],3:[-49,49]}[N]
 dirs=[hd(yaw0+math.radians(k)) for k in ang]
 seq={5:[0,2,1,3,1,2,0,3,1,2],4:[0,2,1,0,2,1,2,0,1,2],3:[0,1]*5}[N]
 if g%2:seq=seq[::-1]
 events=[]
 frame=32+(g*17)%31
 for j,idx in enumerate(seq):
  if frame>463:break
  typ=1 if ang[idx]<0 else 2;h=frame/60
  y=([1.38,1.18,1.32,1.24] if typ==1 else [1.42,1.34,1.48,1.39])[(j+g)%4]
  v=[2.45,2.9,3.25][(g+j)%3]
  events.append((h,idx,typ,y,v))
  frame+=[51,58,62,57,54][(g+j)%5]
 def interp(t,opt,field,default):
  E=[e for e in events if opt in [0,e[2]]]
  k=[(0,default)]
  for e in E:
   val=field(e);k.extend([(e[0]-.14,val),(e[0]+.17,val)])
  k.append((8.45,default))
  return keys(t,*k)
 def direction(e):return math.radians(ang[e[1]])
 def turn(e):return direction(e)+(.56 if e[2]==1 else -.53)
 # Two independent damped compliant grips. Contact speeds from incoming geometry at 240 Hz.
 recoil=np.zeros((1921,2));body=recoil.copy()
 for h,idx,typ,y,v in events:
  args=(typ,h,y,v)
  r0=strike(h-DT,*args);r1=strike(h,*args)
  speed=(r0[0]-r1[0] if typ==1 else r0[2]-r1[2])/DT
  mass,K,C=(8,1350,104) if typ==1 else (5,1040,78)
  J=1.22*speed/(1/6+1/mass)
  ev.append([h,g,int(starts[g]+idx+1),int(starts[g]),typ,J])
  x=b=w=0.;vel=J/mass
  for j in range(round(h*240),min(round(h*240)+310,1921)):
   fade=1-ease(.66,.84,j/240-h)
   recoil[j,typ-1]+=x*fade;body[j,typ-1]+=b*fade
   force=K*(x-b)+C*(vel-w)
   vel-=DT*force/mass;w+=DT*(force-2150*b-378*w)/38
   x+=DT*vel;b+=DT*w
 R=[]
 for frame in range(481):
  t=frame/60;x,a=recoil[frame*4];b,c=body[frame*4]
  f=hd(yaw0+interp(t,0,turn,0))
  ns=hd(yaw0+interp(t,1,direction,-.67));n2=hd(yaw0+interp(t,2,direction,.68))
  shY=interp(t,1,lambda e:e[3]-.025,1.23)
  swY=interp(t,2,lambda e:e[3],1.42)
  lift=max(ease(e[0]-.55,e[0]-.05,t)-ease(e[0]+.08,e[0]+.67,t) for e in events if e[2]==2)
  actors=[]
  for i in range(N):
   if not i:
    feet=m;front=f;anchor=O
    hip=O+Y*(.836-.45*b+.012*math.sin(t*5+g))-ns*(.57*b)-side(n2)*.68*c
    tilt=.04-b*1.7+c*1.32
    left=O+ns*(.442-x)+Y*shY-side(ns)*.105
    hand=O+n2*(.34+.18*lift)+Y*(1.239+(swY-1.639)*lift)-side(n2)*(.115*lift-.093*(1-lift)+a)
    hand+=(1-lift)*(.31*f+.392*side(f)-n2*.34-side(n2)*.093)
    u=unit(n2*(.15+.45*lift)+Y*(1-.20*lift))
   else:
    front=feet=-dirs[i-1]
    h,idx,typ,y,v=min([e for e in events if e[1]==i-1],key=lambda e:abs(e[0]-t))
    r=t-h;ra,hy,hz,q,l,wind=strike(t,typ,h,y,v)
    if typ==2 and r<-.38:hz=keys(r,(-.87,.365),(-.38,.321))
    anchor=O-front*2.025
    idle=(1-l)*math.sin(t*(3+i*.5)+i+2*g)
    stride=.215*(1-ease(-.81,-.19,r)+ease(.24,.83,r))
    hip=anchor+(.116*l-.046*wind-stride+.026*idle)*front+(.837-.062*l+.017*idle)*Y
    tilt=.05+.18*l-.092*wind
    hand=O-front*(ra+stride)+Y*(hy+.039*idle)+side(front)*hz
    q+=.18*idle*(1-ease(-.52,-.08,r)+ease(.22,.65,r))
    u=math.cos(q)*front+math.sin(q)*Y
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
   actors.append([hip,chest,head,sh,off,le,left,*legs,re,hand,hand-.055*u,hand+.7*u,front,feet,ns if not i else Y*0])
  R.append(actors)
 return np.array(R)
P=np.concatenate([build(i,N) for i,N in enumerate(sizes)],axis=1)
print(P.shape,max(reach),len(ev))
np.save(d/'arena.npy',P);P.astype('<f4').tofile(d/'arena.bin')
np.savetxt(out/'events.csv',sorted(ev),delimiter=',',header='time_s,group,attacker,defender,block_type,impulse_Ns',comments='')
