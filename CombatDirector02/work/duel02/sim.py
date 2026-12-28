from pathlib import Path
import numpy as np, math, csv,json,sys
d=Path(__file__).parent;out=d.parents[1]/'outputs/CombatDirector02'
V=lambda *p:np.array(p,float)
X,Y,Z=np.eye(3)
def length(v):return math.sqrt(v@v)
def unit(v):return v/max(length(v),1e-10)
def ease(a,b,t):
 x=max(0,min(1,(t-a)/(b-a)))
 return x*x*(3-2*x)
def keys(t,*k):
 for (a,p),(b,q) in zip(k,k[1:]):
  if t<=b:return p+(q-p)*ease(a,b,t)
 return k[-1][1]
def arm(a,b,pole,l,m,log):
 v=b-a;r=length(v);u=unit(v);q=unit(pole-u*(u@pole))
 along=(l*l-m*m+r*r)/(2*r)
 log.append(r-l-m)
 return a+along*u+q*math.sqrt(max(0,l*l-along*along))
DIST=1.82
def response(distance):
 return 'retreat' if distance<1.94 else 'hold'
def travel(i,h,T):
 # A rear foot goes first when retreating. B lead foot goes first on advance.
 first=(i==0 and h<0) or (i==1 and h>0)
 start=(.43 if i==0 else .23)+(0 if first else .40)
 end=start+.35
 back=(2.12 if i==0 else 1.96)+(.40 if first else 0)
 fd=.27 if i==0 else .205
 if not i and response(DIST)=='hold':fd=0
 w=ease(start,end,T);r=ease(back,back+.35,T)
 return -fd*(w-r),.087*(math.sin(math.pi*w)+math.sin(math.pi*r)) if fd else 0.
def pose(T):
 t=max(0,T-3)
 jab=ease(.42,.99,T)-ease(1.07,1.43,T)
 cut=ease(1.28,1.82,T)-ease(1.84,2.28,T)
 ev=(ease(.47,.94,T)-ease(1.92,2.49,T)) if response(DIST)=='retreat' else 0.


 reach=[];fighters=[]
 wind=ease(.22,.70,t)-ease(.70,1.17,t)
 attack=ease(.68,1.20,t)-ease(1.28,1.83,t)
 press=ease(1.20,1.30,t)-ease(1.42,1.78,t)
 parry=ease(.66,1.12,t)-ease(1.38,1.82,t)
 counter=ease(1.62,2.30,t)-ease(2.44,3.24,t)
 hit=ease(2.30,2.62,t)-ease(2.69,3.72,t)
 beat=math.sin(t*math.pi*1.5)
 for i,s in enumerate((1,-1)):
  load=(-.073*wind+.115*attack-.038*hit if not i else .045*parry-.032*press+.145*counter)
  tilt=(.055-.104*wind+.16*attack-.275*hit if not i else .052+.047*parry-.06*press+.229*counter)
  hip=V(s*(-.91+load),.846+.012*beat-.03*wind*(1-i)-.046*(attack if not i else counter)-.032*hit*(1-i),0)
  dx1,lift1=travel(i,1,T);dx2,lift2=travel(i,-1,T)
  shift=(dx1+dx2)*.5
  drive=(.124*jab+.144*cut) if i else -.038*ev+.069*cut
  sway=.09*(lift2-lift1)/.087
  hip+=V(shift+s*drive,-.05*(jab+cut)-.07*(lift1+lift2)/.087-.038*ev,sway)
  tilt+=(.22*jab+.238*cut) if i else -.194*ev+.126*cut
  up=V(s*math.sin(tilt),math.cos(tilt),0);front=V(s*up[1],-s*up[0],0)
  chest=hip+.458*up
  neck=chest+.192*up
  head=neck+.115*up+.037*front-(.053*hit if i==0 else 0)*front
  yaw=(.22+.33*(attack if not i else counter)-.28*(wind if not i else -.36*parry))
  side=math.cos(yaw)*Z+math.sin(yaw)*front
  sh=chest+.067*up+.208*side
  off=sh-.416*side
  free=chest+front*(.29-.065*hit)+up*(.015+.084*parry)-Z*.156
  elbow=arm(off,free,-Y-.52*Z-.45*front,.32,.32,reach)
  legs=[]
  for h in (1,-1):
   top=hip+.103*h*Z
   foot=V(s*(-.91+.332*h),.095,.231*h)
   dx,dy=travel(i,h,T)
   foot+=V(dx,dy,0)
   knee=arm(top,foot,front+.38*h*Z,.468,.46,reach)
   legs.extend([top,knee,foot])
  fighters.append([hip,chest,head,sh,off,elbow,free,*legs])
 a,b=fighters
 # Guard yields with the attack. A follows B's block until separation.
 guard=V(.301+.073*press,1.052-.028*press,.335)
 red=keys(t,(0,V(.586,1.205,.326)),(.42,V(.56,1.235,.302)),(1.12,guard),(1.38,guard),(1.85,V(.572,1.16,.342)),(2.30,a[1]+X*(.16+.032+.8)),(2.41,a[1]+X*(.16+.032+.8)),(3.05,V(.505,1.09,.32)),(3.74,V(.586,1.205,.326)),(4,V(.586,1.205,.326)))
 rb=keys(t,(0,55),(.5,60),(1.12,90),(1.38,90),(1.82,56),(2.3,0),(2.41,0),(3.07,39),(3.74,55))
 blue=keys(t,(0,V(-.578,1.142,.332)),(.26,V(-.56,1.164,.32)),(.70,V(-.578,1.515,.292)),(1.20,guard+V(.0-.064-.51*math.cos(math.radians(25)),.46,0)),(1.30,guard+V(.0-.064-.51*math.cos(math.radians(25)),.46,0)),(1.84,V(-.647,1.015,.527)),(2.22,V(-.641,.982,.543)),(2.64,V(-.869,1.034,.49)),(3.76,V(-.578,1.142,.332)),(4,V(-.578,1.142,.332)))
 ba=keys(t,(0,49),(.25,46),(.68,26),(1.20,-25),(1.30,-25),(1.78,65),(2.2,72),(2.62,106),(3.76,49))
 if T<3:
  blue=keys(T,(0,blue),(.4,V(-.602,1.19,.33)),(.98,V(-.932,1.024,.536)),(1.35,V(-.945,1.085,.55)),(1.82,V(-.975,.998,.527)),(2.3,V(-.819,1.1,.395)),(3,blue))
  ba=keys(T,(0,49),(.47,52),(.99,78),(1.33,65),(1.8,101),(2.38,74),(3,49))
  red=keys(T,(0,red),(.39,V(.588,1.168,.313)),(.99,V(-.095,1.27,-.021)),(1.07,V(-.095,1.27,-.021)),(1.4,V(.203,.97,.19)),(1.81,V(-.146,1.29,.018)),(2.24,V(.34,1.26,.294)),(3,red))
  rb=keys(T,(0,55),(.42,46),(.99,0),(1.07,0),(1.40,-14),(1.84,25),(2.21,79),(3,55))
 for f,hand,angle,s in [(a,blue,ba,1),(b,red,rb,-1)]:
  u=V(s*math.cos(math.radians(angle)),math.sin(math.radians(angle)),0)
  j=arm(f[3],hand,Z-.28*Y-.16*s*X+.6*u,.326,.344,reach)
  f.extend([j,hand,hand-(.09 if s==1 else .128)*u,hand+(.51 if s==1 else .8)*u])
 return np.array(fighters),np.array(reach)
def pt(p,a,b):
 q=b-a;return a+q*max(0,min(1,(p-a)@q/(q@q)))
def seg(a,b,c,d):
 u=b-a;v=d-c;w=a-c
 A=u@u;B=u@v;C=v@v;D=u@w;E=v@w;det=A*C-B*B
 t=max(0,min(1,(A*E-B*D)/det)) if det>1e-12 else 0
 s=max(0,min(1,(t*B-D)/A));t=max(0,min(1,(E+s*B)/C))
 return length(w+s*u-t*v)
def measure(p):
 a,b=p;g=[seg(*a[-2:],*b[-2:])-.064,length(pt(a[1],*b[-2:])-a[1])-.192]
 for i in (0,1):
  q=p[1-i];shaft=p[i,-2:]
  for j,r in [(0,.14),(1,.16),(2,.135),(6,.067),(14,.067)]:
   if i==1 and j==1:continue
   g.append(length(pt(q[j],*shaft)-q[j])-r-.032)
  for j,k,r in [(0,1,.116),(3,13,.065),(13,14,.05),(4,5,.065),(5,6,.052),(7,8,.087),(10,11,.087)]:
   g.append(seg(*shaft,q[j],q[k])-r-.032)
  for j,r in [(0,.14),(1,.16),(2,.135),(6,.067)]:
   g.append(length(pt(p[i,j],*shaft)-p[i,j])-r-.032)
 return g
if __name__=='__main__':
 times=np.arange(1681)/240
 poses,R=map(np.stack,zip(*(pose(t) for t in times)))
 g=np.array([measure(p) for p in poses])*1000
 print('reach errors',R.max(0),times[R.argmax(0)])
 print('negative',[(i,round(float(e),3),round(float(times[g[:,i].argmin()]),3)) for i,e in enumerate(g.min(0)) if e<-.001])
 print('contact',[(times[v[0]],times[v[-1]]) if len(v) else None for v in [np.where(g[:,i]<.00001)[0] for i in (0,1)]])
 print('other min',g[:,2:].min())
 poses[::4].astype('<f4').tofile(d/'poses.bin')
 np.save(d/'poses.npy',poses)
 np.save(d/'gap.npy',g)
