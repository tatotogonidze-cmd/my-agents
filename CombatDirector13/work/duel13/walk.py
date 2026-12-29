from action import *
def ground(p):return (p[9]+p[12])*.5*[1,0,1]
def walk(P,i,first,end,dest,F):
 a=P[first,i];A=ground(a);r=races[i]
 steps=(end-first)//12
 way=unit(dest-A) if length(dest-A)>.7 else F
 angle=lambda x:math.atan2(x[2],x[0])
 wrap=lambda x:(x+math.pi)%(2*math.pi)-math.pi
 h=angle(a[17]);m=h+wrap(angle(way)-h);b=m+wrap(angle(F)-m)
 def axes(s):
  y=h+(m-h)*ease(0,3,s)+(b-m)*ease(steps-3,steps,s)
  f=V(math.cos(y),0,math.sin(y));return f,np.cross(f,Y)
 def step(s,sign):
  f,z=axes(s);u=np.clip((s-2)/(steps-4),0,1)
  w=ease(steps-3,steps,s)
  return blend(A,dest,u)+.095*Y+sign*(z*(.13+([.194,.252,.261][r]-.13)*w)+f*[.286,.302,.256][r]*w)
 feet={1:a[9],-1:a[12]}
 L=info['segment_lengths_m']['8'][r];torso=length(a[1]-a[0])
 for st in range(steps):
  sign=(-1)**st;v=feet[sign];goal=step(steps if st>=steps-2 else st+1,sign)
  for k in range(1,13):
   s=st+k/12;u=ease(0,1,k/12);feet[sign]=blend(v,goal,u)+Y*.105*math.sin(math.pi*u)
   f,z=axes(s);p=a.copy();w=ease(0,2,s);beat=math.sin(s*math.pi);run=w*(1-ease(steps-2,steps,s))
   p[9],p[12]=feet[1],feet[-1]
   hip=(p[9]+p[12])/2;hip[1]=blend(a[0,1],hipY[r]-.022,w)-run*(.072+.018*math.cos(2*math.pi*s))
   for j,sg in [(7,1),(10,-1)]:
    off=blend(a[j]-a[0],sg*.103*z,w)
    horizontal=(hip+off-p[j+2])*[1,0,1]
    hip[1]=min(hip[1],p[j+2,1]+math.sqrt((2*L-.001)**2-horizontal@horizontal))
   p[0]=hip
   for j,sg in [(7,1),(10,-1)]:p[j]=hip+blend(a[j]-a[0],sg*.103*z,w)
   up=unit(blend(unit(a[1]-a[0]),Y+(.06+.16*run)*f,w))
   p[1]=hip+torso*up;p[2]=p[1]+.30*up+.025*f
   sh=unit(blend(unit(a[3]-a[4]),z,w))*length(a[3]-a[4])/2
   p[3]=p[1]+.055*up+sh;p[4]=p[3]-2*sh
   p[17]=f;p[18]=unit(blend(a[18],f,w));p[19]=unit(blend(a[19],f,w)) if i in guards else Y*0
   p[6]=p[1]+blend(a[6]-a[1],(.32+.086*beat*run)*f-.31*z-.08*Y,w)
   p[14]=p[1]+blend(a[14]-a[1],(.33-.075*beat*run)*f+.37*z-.10*Y,w)
   axis=unit(blend(unit(a[16]-a[14]),Y+(.58-.31*run)*f+.12*z,w))
   p[15]=p[14]-.041*axis;p[16]=p[14]+.7*axis
   q=p.copy()
   for j,l,c,pole in [(7,8,9,f+.35*z),(10,11,12,f-.35*z),(3,13,14,z-Y-f*.4),(4,5,6,-z-Y-f*.4)]:
    q[l]=(p[j]+p[c])/2+blend(a[l]-(a[j]+a[c])/2,.21*unit(pole),w)
   solve(p,q,i);P[first+st*12+k,i]=p
