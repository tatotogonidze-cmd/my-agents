import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
DT=1/240;T=np.arange(1681)*DT
origin=-.68*X
D=math.radians(49)
hits=[(1.4,1,1.41,2.45),(3.4,2,1.125,2.9),(5.4,1,1.295,3.25)]
def heading(a):return X*math.cos(a)+Z*math.sin(a)
def plan(t):
 a=keys(t,(0,0),(.87,-D),(1.93,-D),(2.99,D),(3.98,D),(5.02,-D),(5.98,-D),(7,0))
 y=keys(t,(0,1.22),(1.15,1.385),(1.8,1.385),(3,1.166),(3.95,1.166),(5.12,1.269),(5.95,1.269),(7,1.22))
 return heading(a),y
def strike(t,i):
 h,_,y,v=min((e for e in hits if e[1]==i),key=lambda e:abs(e[0]-t))
 r=t-h
 wind=ease(-.87,-.42,r)-ease(-.42,-.03,r)
 l=ease(-.59,.02,r)-ease(.14,.84,r)
 # Grip coordinate measured radially from defender. Blade advances toward smaller radii.
 angle=keys(r,(-1,52),(-.42,86 if i==1 else 18),(-.035,0),(.13,0),(.83,52))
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
 hand_y=keys(r,(-.91,1.15),(-.42,1.51 if i==1 else .996),(-.03,y),(.13,y),(.76,1.15))
 z=keys(r,(-.87,.365),(-.38,.445),(-.015,.141),(.085,.141),(.78,.365))
 return ra,hand_y,z,q,l,wind
def run(scale):
 x=b=v=w=0.;events=[];data=[];prev=[None]*3;P=[];reach=[]
 for t in T:
  f,y=plan(t);z=np.cross(f,Y)
  attacks=[strike(t,i) for i in (1,2)]
  J=0.
  for i,(ra,hy,hz,q,l,wind) in enumerate(attacks,1):
   n=heading(-D if i==1 else D)
   tip=n*(ra-.7*math.cos(q))+Y*(hy+.7*math.sin(q))-np.cross(n,Y)*hz
   diff=tip-(f*(.442+.125-x)+Y*y-z*.105)
   gap=diff@f-.037;radius=length(diff-f*(diff@f))
   if radius<.275 and prev[i]!=None and prev[i]>1e-8 and gap<=1e-8:
    speed=(prev[i]-gap)/DT
    J=scale*1.22*speed/(1/6+1/8)
    events.append([float(t),i,float(speed),float(J),float(radius)])
    x+=max(0,-gap) # remove residual overlap at impact
    v+=J/8
   prev[i]=gap
  data.append([t,J,x,v,b,w])
  actors=[]
  for i in range(3):
   if i==0:
    front=f;side=z;feet=X;anchor=origin
    hip=anchor+Y*(.836-.45*b)-f*(.57*b)
    tilt=.04-b*1.7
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
    left=origin+f*(.442-x)+Y*y-z*.105
    hand=chest+.23*f+.45*z-.15*Y
    u=unit(.13*f+Y+.21*z)
   else:
    left=chest+.285*front-.232*side-.018*Y
    hand=origin-front*ra+Y*hy+side*hz
    u=math.cos(q)*front+math.sin(q)*Y
   le=arm(off,left,-Y-.81*side-.26*front,.322,.338,reach)
   re=arm(sh,hand,side-.32*Y-.24*front,.33,.348,reach)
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
 print(scale,events,'reach',max(reach),'peak',np.max(data,axis=0)[[2,4]])
 return np.array(P),np.array(data),events
if __name__=='__main__':
 summary={}
 for name,scale in [('normal',1),('zero',0),('strong',1.4)]:
  p,a,e=run(scale)
  if name=='normal':p[::4].astype('<f4').tofile(d/'poses.bin')
  np.save(d/(name+'.npy'),p)
  np.savetxt(out/(name+'.csv'),a,delimiter=',',header='time_s,impulse_Ns,shield_m,shield_m_s,body_m,body_m_s',comments='')
  summary[name]=dict(events=e,peak_shield_mm=1000*a[:,2].max(),peak_body_mm=1000*a[:,4].max())
 (out/'events.json').write_text(json.dumps(summary,indent=2))