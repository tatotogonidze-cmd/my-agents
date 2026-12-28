import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
def pose(t):
 def pulse(a,b,c,e):return ease(a,b,t)-ease(c,e,t)
 def k(*args):return keys(t,*args)
 jab=pulse(.34,.94,1,1.38);cut=pulse(1.32,1.8,1.87,2.27)
 lunge=pulse(3.53,4.2,4.26,4.66);rip=pulse(4.77,5.3,5.37,5.83)
 recoil=pulse(5.3,5.69,5.77,6.73);yielding=pulse(4.2,4.43,4.46,4.85)
 block=pulse(1.22,1.69,1.94,2.35);brace=pulse(3.52,4.06,4.41,4.78);last=pulse(4.65,5.17,5.401,5.97)
 out=[];reach=[]
 for i,s in enumerate([1,-1]):
  legs=[];steps=[]
  for h in [1,-1]:
   x=y=0.
   for begin,delta,first in ([(.42,-.19,-1),(2.32,.19,1),(3.48,.18,1),(5.34,-.24,-1),(6.27,.06,1)] if not i else [(.22,.17,1),(2.18,-.17,-1),(4.24,-.14,-1),(4.93,.14,1)]):
    a=begin+(.32 if h!=first else 0);u=ease(a,a+.29,t);x+=delta*u;y+=.079*math.sin(math.pi*u)
   steps.append(V(s*(-.96+.285*h+x),.095+y,.215*h))
  mid=(steps[0]+steps[1])/2
  sway=.83*(steps[1][1]-steps[0][1])
  load=(.101*lunge-.051*recoil-.052*jab if not i else .099*jab+.08*cut+.119*rip-.057*yielding)
  hip=V(mid[0]+s*load,.824-.77*(mid[1]*2-.19)-.039*(cut+jab+lunge+rip)-.061*(recoil+yielding),sway)
  tilt=.049+(.207*lunge-.28*recoil-.15*jab if not i else .18*jab+.155*cut+.233*rip-.174*yielding)
  up=V(s*math.sin(tilt),math.cos(tilt),0);f=V(s*up[1],-s*up[0],0)
  chest=hip+up*(.50 if not i else .415);head=chest+up*(.32 if not i else .284)+f*.034
  yaw=.15+.31*(lunge if not i else jab+cut+rip)-.4*(block+last if not i else brace)
  side=(math.cos(yaw)*Z+math.sin(yaw)*f)*(.194 if not i else .247)
  sh=chest+.061*up+side;off=sh-2*side
  guard=chest+.331*f-.237*Z-.045*Y
  if not i: guard=guard*(1-block-last)+block*V(-.722,1.463,-.042)+last*V(-.349,1.166,-.05)
  else:guard=guard*(1-brace)+brace*V(.53,1.304,-.05)
  el=arm(off,guard,-Y-.79*Z-.37*f,.32,.32,reach)
  for h,foot in zip([1,-1],steps):
   top=hip+.103*h*Z
   legs.extend([top,arm(top,foot,f+.38*h*Z,.468,.46,reach),foot])
  out.append([hip,chest,head,sh,off,el,guard,*legs])
 for i,s in enumerate([1,-1]):
  p=out[i];g=p[1]+V(.315*s,-.105,.392)
  if not i:
   hand=k((0,g),(.41,g),(.98,V(-.862,1.063,.52)),(1.77,V(-.921,1.036,.54)),(2.78,g),(3.53,V(-.595,1.31,.505)),(4.2,V(.368-.70*math.cos(math.radians(17)),1.476,.164)),(4.26,V(.368-.70*math.cos(math.radians(17)),1.476,.164)),(4.46,V(-.409,1.158,.43)),(4.85,V(-.485,1.021,.495)),(5.42,V(-.531,.96,.517)),(5.86,g),(7,g))
   angle=k((0,52),(.98,84),(1.8,103),(2.8,52),(3.53,32),(4.2,-17),(4.26,-17),(4.473,55),(4.84,76),(5.5,68),(7,52))
  else:
   hand=k((0,g),(.36,V(.622,1.14,.39)),(.94,V(-.021,1.225,.134)),(1,V(-.021,1.225,.134)),(1.36,V(.398,.953,.317)),(1.8,V(-.56+.70*math.cos(math.radians(24)),1.207,.112)),(1.87,V(-.56+.70*math.cos(math.radians(24)),1.207,.112)),(2.4,V(.59,1.308,.422)),(3,g),(4.19,V(.68,1.101,.53)),(4.63,V(.803,1.192,.489)),(5.3,V(.513,1.021,.121)),(5.37,V(.513,1.021,.121)),(5.64,V(.69,.965,.447)),(6.3,g),(7,g))
   angle=k((0,57),(.39,45),(.94,0),(1,0),(1.36,-19),(1.8,24),(1.87,24),(2.32,86),(3,57),(4.2,98),(4.65,47),(5.3,0),(5.37,0),(6.3,57),(7,57))
  u=V(s*math.cos(math.radians(angle)),math.sin(math.radians(angle)),0)
  if (i and (1.52<t<2.2 or 5.<t<5.66)) or (not i and 3.85<t<4.48): hand[0]=s*min(s*hand[0],s*out[1-i][6][0]-.162-s*.7*u[0]
  )
  p.extend([arm(p[3],hand,Z-Y,.326,.344,reach),hand,hand-.055*u,hand+.70*u])
 return np.array(out),reach
P,R=map(np.array,zip(*(pose(t/240) for t in range(1681))))
print(R.max(0),R.argmax(0)/240)
np.save(d/'poses.npy',P)
