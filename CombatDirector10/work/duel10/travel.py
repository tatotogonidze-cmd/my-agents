from brain import *
def basis(phi):
 f=hd(phi);return np.stack([f,Y,side(f)])
def wrap(a):return (a+math.pi)%(2*math.pi)-math.pi
def walk(start,end,steps,reach):
 A,B=[(p[9]+p[12])*.5 for p in (start,end)]
 way=unit(B-A);a,b,c=[math.atan2(f[2],f[0]) for f in (start[17],way,end[17])]
 b=a+wrap(b-a);c=b+wrap(c-b)
 M0=basis(a);M1=basis(c)
 def angle(s):
  return a+(b-a)*ease(0,2.5,s)+(c-b)*ease(steps-2.5,steps,s)
 def target(sign,s):
  u=max(0,min(1,(s-1)/(steps-2)))
  m=basis(angle(s))
  wide=1-ease(0,2,s)+ease(steps-2,steps,s)
  return A+(B-A)*u+sign*(m[0]*.285*wide+m[2]*(.127+.073*wide))
 feet={h:[(0,target(h,0))] for h in [1,-1]}
 for j in range(steps):
  h=(-1)**j;feet[h].append((j+1,target(h,steps if j>=steps-2 else j+1)))
 res=[]
 for frame in range(steps*12+1):
  s=frame/12;M=basis(angle(s));f,up,z=M
  legs=[];both=[]
  for h in [1,-1]:
   q=feet[h][0][1]
   for n,r in feet[h][1:]:
    t=ease(n-1,n,s);q=q+(r-q)*t+Y*.106*math.sin(t*math.pi)
   both.append(q)
  u=ease(0,steps,s);fade=ease(0,1.8,s)-ease(steps-1.8,steps,s)
  hip=(both[0]+both[1])*.5
  hip[1]=start[0,1]*(1-u)+end[0,1]*u-fade*(.095+.021*math.cos(s*math.pi*2))
  hip+=fade*.024*math.sin(s*math.pi)*z
  tilt=.05+.17*fade
  spine=math.cos(tilt)*Y+math.sin(tilt)*f
  chest=hip+.446*spine;head=chest+.30*spine+.025*f
  sh=chest+.055*spine+.207*z;off=sh-.414*z
  beat=math.sin(s*math.pi)
  left=chest+(.285+.121*beat*fade)*f-.232*z-Y*(.018+.082*fade)
  def orient(v,w):return ((1-u)*(v@M0.T)+u*(w@M1.T))@M
  hand=hip+orient(start[14]-start[0],end[14]-end[0])*(1-fade)+fade*(f*(.333-.059*beat)+z*.361+Y*(.367-.038*beat))
  sword=unit((1-fade)*orient(start[16]-start[14],end[16]-end[14])+fade*(Y+.24*f+.15*z))
  le=arm(off,left,-Y-.81*z-.26*f,.322,.338,reach)
  re=arm(sh,hand,z-.32*Y-.27*f,.33,.348,reach)
  for h,q in zip([1,-1],both):
   top=hip+.103*h*z
   knee=arm(top,q,f+.37*h*z,.47,.465,reach)
   legs.extend([top,knee,q])
  res.append([hip,chest,head,sh,off,le,left,*legs,re,hand,hand-.055*sword,hand+.7*sword,f,f,0*Y,Y])
 return np.array(res)
