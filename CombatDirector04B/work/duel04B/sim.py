import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
DT=1/240;T=np.arange(961)*DT
origin=-.68*X
D=math.radians(49)
hits=[(1.4,1,1.41,2.45),(1.8,2,1.42,2.9)]
def heading(a):return X*math.cos(a)+Z*math.sin(a)
def plan(t):


 return heading(keys(t,(0,0),(1.19,-.32),(1.35,-.32),(1.85,.38),(2.19,.38),(3.3,0))),keys(t,(0,1.21),(1.18,1.385),(1.54,1.385),(2.43,1.21))
def strike(t,i):
 h,_,y,v=min((e for e in hits if e[1]==i),key=lambda e:abs(e[0]-t))
 r=t-h
 wind=ease(-.87,-.42,r)-ease(-.42,-.03,r)
 l=ease(-.59,.02,r)-ease(.14,.84,r)
 # Grip coordinate measured radially from defender. Blade advances toward smaller radii.
 angle=keys(r,(-1,52),(-.42,86 if i==1 else 80),(-.035,0),(.13,0),(.83,52))
 q=math.radians(angle)
 ra=1.712+.109*wind
 contact=.442+.162+.7
 if r<0:
  w=min(1,-r/.44)
  # Cubic Hermite blend. Match incoming speed over the last discrete interval.
  a=DT/.44
  target={2.45:2.539224537,2.9:2.995300926,3.25:3.350027006}[v]
  slope=(target-(1.712+.109*(1-ease(-.42,-.03,-DT))-contact)*a*a*(3-2*a)/DT)/(1-a)**2
  ra=contact+(ra-contact)*w*w*(3-2*w)+slope*.44*w*(1-w)**2
 else:
  ra=contact+(.226*(1-math.exp(-r*10)))+(.408-.226)*ease(.1,.68,r)
 hand_y=keys(r,(-.91,1.15),(-.42,1.51 if i==1 else 1.5),(-.03,y),(.13,y),(.76,1.15))
 z=keys(r,(-.87,.365),(-.38,.445),(-.015,.141),(.085,.141),(.78,.365))
 if i==2:
  # Crosswise cut, followed by a retreat from the parrying blade
  if r<0:
   p=min(1,-r/.29)
   z=.141+.18*(p*p*(3-2*p))+.29*2.12*p*(1-p)**2 if r>-.38 else keys(r,(-.87,.365),(-.38,.321))
  else:
   z=.141+.224*(1-math.exp(-r*11))
   q+=math.radians(-29)*(ease(0,.206,r)-ease(.206,.51,r))
 return ra,hand_y,z,q,l,wind
def run(scale):
 ns=heading(-D);zs=np.cross(ns,Y);n2=heading(D);z2=np.cross(n2,Y)
 a=c=j=k=0.
 x=b=v=w=0.;events=[];data=[];prev=[None]*3;P=[];reach=[]
 for t in T:
  f,y=plan(t);z=np.cross(f,Y)
  attacks=[strike(t,i) for i in (1,2)]
  J=K=0.
  lift=ease(1.27,1.77,t)-ease(1.99,2.84,t)
  blade=unit(n2*(.15+.45*lift)+Y*(1-.20*lift))
  grip=n2*(.34+.18*lift)+Y*(1.239-.219*lift)-z2*(.115*lift-.093*(1-lift)+a)
  for i,(ra,hy,hz,q,l,wind) in enumerate(attacks,1):
   n=heading(-D if i==1 else D)
   tip=n*(ra-.7*math.cos(q))+Y*(hy+.7*math.sin(q))-np.cross(n,Y)*hz
   if i==2:
    u=-n2*math.cos(q)+Y*math.sin(q)
    delta=n2*ra+Y*hy-z2*hz-grip
    co=blade@u
    sd=(delta@blade-co*(delta@u))/max(1-co*co,1e-12)
    sa=co*sd-delta@u
    gap=-delta@z2-.026
    if .16<sd<.7 and .16<sa<.7 and prev[i]!=None and prev[i]>1e-8 and gap<=1e-8:
     speed=(prev[i]-gap)/DT
     K=scale*1.22*speed/(1/6+1/5)
     events.append([float(t),i,float(speed),float(K),float(sd),float(sa)])
     j+=K/5
    prev[i]=gap
    continue
   diff=tip-(ns*(.442+.125-x)+Y*y-zs*.105)
   gap=diff@ns-.037;radius=length(diff-ns*(diff@ns))
   if radius<.275 and prev[i]!=None and prev[i]>1e-8 and gap<=1e-8:
    speed=(prev[i]-gap)/DT
    J=scale*1.22*speed/(1/6+1/8)
    events.append([float(t),i,float(speed),float(J),float(radius)])
    x+=max(0,-gap) # remove residual overlap at impact
    v+=J/8
   prev[i]=gap
  data.append([t,J,x,v,b,w,K,a,j,c,k])
  actors=[]
  for i in range(3):
   if i==0:
    front=f;side=z;feet=X;anchor=origin
    hip=anchor+Y*(.836-.45*b)-ns*(.57*b)-z2*.68*c
    tilt=.04-b*1.7+c*1.32
   else:
    front=-heading(-D if i==1 else D);side=np.cross(front,Y);feet=front
    ra,hy,hz,q,l,wind=attacks[i-1]
    anchor=origin-front*2.025
    hip=anchor+(.116*l-.046*wind)*front+(.837-.062*l)*Y
    tilt=.05+.18*l-.092*wind
   up=Y*math.cos(tilt)+front*math.sin(tilt)
   chest=hip+up*(.48 if not i else .446)
   head=chest+.30*up+.025*front
   sh=chest+.055*up+.207*side;off=sh-.414*side
   if not i:
    left=origin+ns*(.442-x)+Y*y-zs*.105
    hand=origin+grip
    u=blade
   else:
    left=chest+.285*front-.232*side-.018*Y
    hand=origin-front*ra+Y*hy+side*hz
    u=math.cos(q)*front+math.sin(q)*Y
   le=arm(off,left,-Y-.81*side-.26*front,.322,.338,reach)
   re=arm(sh,hand,(side-1.18*Y-.34*front if not i else side-(.32 if i==1 else .32)*Y-.24*front),.33,.348,reach)
   legs=[]
   for h in (1,-1):
    lat=np.cross(feet,Y);top=hip+.103*h*lat
    foot=anchor+.095*Y+h*((.145 if not i else .285)*feet+(.311 if not i else .20)*lat)
    knee=arm(top,foot,feet+.37*h*lat,.47,.465,reach)
    legs.extend([top,knee,foot])
   actors.append([hip,chest,head,sh,off,le,left,*legs,re,hand,hand-.055*u,hand+.7*u,front,feet])
  P.append(actors)
  force=1350*(x-b)+104*(v-w)
  v-=DT*force/8;w+=DT*(force-2150*b-378*w)/38
  x+=DT*v;b+=DT*w
  force=1040*(a-c)+78*(j-k)
  j-=DT*force/5;k+=DT*(force-2150*c-378*k)/38
  a+=DT*j;c+=DT*k
 print(scale,events,'reach',max(reach),'peak',np.max(data,axis=0)[[2,4]])
 return np.array(P),np.array(data),events
if __name__=='__main__':
 summary={}
 for name,scale in [('normal',1),('zero',0),('strong',1.4)]:
  p,a,e=run(scale)
  if name=='normal':p[::2].astype('<f4').tofile(d/'poses.bin')
  if name=='normal':np.ascontiguousarray(a[::2,[2,7]]*1000,dtype='<f4').tofile(d/'hud.bin')
  np.save(d/(name+'.npy'),p)
  np.savetxt(out/(name+'.csv'),a,delimiter=',',header='time_s,impulse_Ns,shield_m,shield_m_s,body_m,body_m_s,blade_impulse_Ns,sword_m,sword_m_s,torso2_m,torso2_m_s',comments='')
  summary[name]=dict(events=e,peak_shield_mm=1000*a[:,2].max(),peak_body_mm=1000*a[:,4].max())
 (out/'events.json').write_text(json.dumps(summary,indent=2))