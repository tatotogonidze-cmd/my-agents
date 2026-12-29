import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
names=['human','orc','dwarf']
hipY=[.858,.958,.594];trunk=[.472,.556,.365];neck=[.304,.321,.26]
width=[.195,.284,.224];rad=[.154,.203,.168];armL=[.348,.407,.319]
legL=[.477,.53,.375];blade=[.804,.714,.765]
block=[22/30,30/30,26/30];finish=[57/30,69/30,63/30]
def pose(A,B,t):
 b=block[A];h=finish[A]
 def pulse(a,b,c,d):return ease(a,b,t)-ease(c,d,t)
 def K(*q):return keys(t,*q)
 wind=pulse(.04,b-.32,b-.29,b-.05)
 hit=pulse(b-.41,b,b+.052,b+.43)
 draw=pulse(b+.10,b+.52,h-.43,h-.11)
 drive=pulse(h-.51,h,h+.08,h+.61)
 guard=pulse(.07,b-.085,b+.13,b+.55)
 shock=pulse(b,b+.144,b+.15,b+.48)*[.68,1.24,.91][A]*[1,.79,.61][B]
 loss=ease(h,h+[.29,.38,.22][B],t)
 settle=ease(h+.23,h+[.91,.82,.74][B],t)
 recoil=loss-.74*settle
 by=.52*(hipY[A]+trunk[A])+.48*(hipY[B]+trunk[B])+[.02,.096,-.08][A]
 P=[];reach=[]
 for i,j in enumerate([A,B]):
  s=1-2*i
  anchor=-.874*s
  if not i:
   power=[.222,.164,.197][j]
   dx=.082*hit+power*drive-.06*wind-.041*draw
   down=.041*hit+.058*drive+[.027,.088,.071][j]*draw
   lean=[.04,.17,.065][j]+[.21,.29,.17][j]*drive+.132*hit-[.06,.23,.10][j]*(wind+draw)
  else:
   dx=.031*guard-.07*shock-[.108,.116,.062][B]*recoil-.036*settle
   down=[.025,.054,.059][j]*guard+.034*shock+[.05,.115,.036][B]*loss+[.262,.211,.121][B]*settle
   lean=[.052,.154,.065][j]-.14*shock-[.42,.50,.33][B]*loss+[.84,.16,.94][B]*settle
   impact=pulse(h,h+[.11,.18,.135][A],h+.20,h+.49)
   down+=[.034,.109,-.049][A]*impact
   lean+=[.124,-.161,-.074][A]*impact
   dx-=[.051,.061,.012][A]*impact
  hip=V(anchor+s*dx,hipY[j]-down,0)
  up=math.cos(lean)*Y+s*math.sin(lean)*X
  chest=hip+up*trunk[j]
  if i:chest=hip+trunk[j]*unit(up+Z*[.092,-.065,.107][A]*impact)
  head=chest+neck[j]*up+X*s*[.026,.084,.036][j]
  yaw=(.13+(.14 if j==1 else .38)*drive+(.035 if j==1 else .12)*hit-.23*draw if not i else .08-.31*guard-.27*settle)
  offset=width[j]*unit(Z*math.cos(yaw)+s*X*math.sin(yaw)+Y*(.34*impact if i and A==2 else 0))
  sh=chest+.06*up+offset;off=sh-2*offset
  if i:
   ready=chest-X*(.306-.086*settle)-Z*(.448+.042*settle)-Y*(.064+.053*settle)
   cover=V(.52+.064*shock,by-[.034,.066,.017][j]-.045*shock,-.063-.017*j)
   left=(1-guard)*ready+guard*cover
   hand=chest-X*(.272-.185*settle)+Z*(.496+.045*guard+.044*settle)-Y*(.135+.131*settle)
   theta=math.radians([53,65,51][B]+32*guard-([52,27,49][B])*settle+18*recoil)
   u=-X*math.cos(theta)+Y*math.sin(theta)
  else:
   left=chest+X*(.278-.14*drive)-Z*(.328+.11*drive)-Y*.083
  le=arm(off,left,-Y-.88*Z-X*s*.44,armL[j],armL[j],reach)
  legs=[]
  for z in (1,-1):
   top=hip+Z*.109*z
   foot=V(anchor+s*[.286,.302,.256][j]*z,.095,[.194,.252,.261][j]*z)
   knee=arm(top,foot,s*X+.42*z*Z,legL[j],legL[j],reach)
   legs.extend([top,knee,foot])
  P.append([hip,chest,head,sh,off,le,left,*legs])
  if i:P[i].extend([arm(sh,hand,Z-.61*Y+.26*X,armL[j],armL[j],reach),hand,hand-(.031 if B==2 else .046)*u,hand+blade[j]*u])
 L=blade[A];C=P[1][1];base=hipY[A]+trunk[A]
 if t>h:
  tilt0=[.052,.154,.065][B]
  C=V(.874-trunk[B]*math.sin(tilt0),hipY[B]+trunk[B]*math.cos(tilt0),0)
 yb=base+[-.042,.03,-.093][A]
 yf=base+[-.076,-.005,-.045][A]
 zb=[-.05,-.076,-.04][A];zf=[-.128,-.129,-.084][A]
 lb=math.sqrt(L*L-zb*zb);lf=math.sqrt(L*L-zf*zf)
 ab=math.asin(np.clip((by-yb)/lb,-.8,.8))
 af=math.asin(np.clip((C[1]-yf)/lf,-.8,.8))
 initial=math.radians([31,64,39][A])
 windup=math.radians([18,76,-28][A])
 back=math.radians([12,80,-24][A])
 angle=K((0,initial),(b-.33,windup),(b-.125,ab),(b+.066,ab),(b+.46,back),(h-.39,back),(h-.145,af),(h+.064,af),(h+.71,initial))
 dz=K((0,0),(b-.19,zb),(b+.066,zb),(b+.47,0),(h-.145,zf),(h+.064,zf),(h+.59,0))
 u=(math.sqrt(L*L-dz*dz)*(math.cos(angle)*X+math.sin(angle)*Y)+dz*Z)/L
 p0=V(-.538,base-.118,.343)
 p1=V(-.613,base+[.012,.136,-.106][A],.395)
 p2=V(-.594,base+[-.054,.19,-.118][A],.431)
 pb=V(P[1][6][0]-.162,by,.091)-lb*(math.cos(ab)*X+math.sin(ab)*Y)-zb*Z
 pf=C-X*(rad[B]+.013)-lf*(math.cos(af)*X+math.sin(af)*Y)-zf*Z
 hand=K((0,p0),(b-.34,p1),(b,pb),(b+.052,pb),(b+.45,p2),(h-.4,p2),(h,pf),(h+.045,pf),(h+.57,p0))
 if t<b+.36:hand[0]=min(hand[0],P[1][6][0]-.162-L*u[0])
 else:hand[0]=min(hand[0],C[0]-rad[B]-.013-L*u[0])
 P[0].extend([arm(P[0][3],hand,Z-.23*Y-.022*X,armL[A],armL[A],reach),hand,hand-(.031 if A==2 else .046)*u,hand+L*u])
 return np.array(P),reach
if __name__=='__main__':
 clips=[]
 for a in range(3):
  for b in range(3):
   p,r=map(np.stack,zip(*(pose(a,b,t/240) for t in range(817))))
   print(a,b,'reach',r.max(),np.unravel_index(r.argmax(),r.shape))
   clips.append(p)
 P=np.stack(clips)
 np.save(d/'poses.npy',P);P[:,::4].astype('<f4').tofile(d/'poses.bin')
