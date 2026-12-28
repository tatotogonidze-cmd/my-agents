import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
DT=1/240
def strike(t,i,h,y,v):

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
