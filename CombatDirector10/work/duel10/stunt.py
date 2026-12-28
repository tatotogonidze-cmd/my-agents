from base import *
def side(u):return V(-u[2],0,u[0])
def stunt(row,style,defense,r,advance,active,reach):
 # Lift, bend knees through IK, rotate about the moving pelvis in three dimensions.
 p=np.array(row)
 axis=p[17];lat=side(axis)

 if style not in ['comet','vault','cyclone']:return p
 start,finish={'comet':(-.83,-.04),'vault':(-.70,-.015),'cyclone':(-.76,-.045)}[style]
 if r<=start or r>=finish:return p
 s=(r-start)/(finish-start);e=s*s*(3-2*s);b=math.sin(math.pi*s)**2
 jump={'comet':1.05,'vault':.73,'cyclone':.38}[style]*b
 pivot=p[0].copy()
 for j,sign in [(7,1),(10,-1)]:
  p[j+2]+=b*(Y*(.31 if sign==1 else .16)-axis*(.02 if sign==1 else .16))
  p[j+1]=arm(p[j],p[j+2],axis+.37*sign*lat,.47,.465,reach)
 spinaxis=unit(Y+.19*axis) if style=='cyclone' else unit(axis+.16*Y)
 if style=='vault':spinaxis=lat
 angle=(-1 if style=='comet' and active!=2 else 1)*2*math.pi*e if style!='vault' else -.52*math.sin(2*math.pi*s)*b
 def rotate(q):
  return q*math.cos(angle)+np.cross(spinaxis,q)*math.sin(angle)+np.outer(q@spinaxis,spinaxis)*(1-math.cos(angle))
 p[:17]=rotate(p[:17]-pivot)+pivot+Y*jump
 p[17:]=rotate(p[17:])
 return p
def rebound(row,duration,kind,reach):
 p=np.array(row);front=p[17];z=side(front)
 if kind=='riposte':
  s=(duration+.43)/.406
  height=.35
 else:
  s=duration/.72
  height=.42
 if not 0<s<1:return p
 b=math.sin(s*math.pi)**2
 for i,h in [(7,1),(10,-1)]:
  p[i+2]+=b*(Y*(.32 if h==1 else .14)-front*.06)
  p[i+1]=arm(p[i],p[i+2],front+z*.36*h,.47,.465,reach)
 if kind=='rebound':
  # Recoil around the pelvis after the blades part.
  ang=.58*b
  pivot=p[0].copy()
  def turn(q):return q*math.cos(ang)+np.cross(z,q)*math.sin(ang)+np.outer(q@z,z)*(1-math.cos(ang))
  p[:17]=pivot+turn(p[:17]-pivot)-front*.36*b
  p[17:]=turn(p[17:])
 p[:17]+=Y*height*b
 return p
