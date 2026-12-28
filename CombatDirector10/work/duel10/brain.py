import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
import random
races=[0,2,2,1,1,1,2,2,0,1,1,0,0,2,0,1,0,0,2,2,0,1,0,1,2,1,2,1,2,0]
sizes=[5,2,3,3,4,2,3,5,3]
starts=[int(x) for x in np.cumsum([0]+sizes[:-1])]
angles=[-77,-25,25,77]
centers=[(-5.5+4.85*(g//3),6.22-6.22*(g%3)) for g in range(9)]
yaw=[.08,-.08,.16,-.18,.02,-.05,.14,-.1,.1]
DURATION=18
def hd(a):return V(math.cos(a),0,math.sin(a))
def side(u):return V(-u[2],0,u[0])
def center(g):return V(centers[g][0],0,centers[g][1])
def pos(g,k):return center(g)+2.24*hd(yaw[g]+math.radians(angles[k]))
class Agent:
 def __init__(self,id,g,k):
  self.id=id;self.group=g;self.slot=k;self.rng=random.Random(737+id*71)
  self.aggression=self.rng.uniform(.43,.97);self.energy=self.rng.uniform(.72,1.)
  self.ready=self.rng.randint(0,10);self.last=-125;self.used=0;self.style=''
  self.watch=55+self.rng.randrange(157);self.arrival=0;self.alert=False
  self.roam=self.rng.uniform(.07,.36);self.moves=0;self.cool=0
 def bid(self,t,focus):
  if t<self.ready or self.energy<.26:return -1
  return .43*self.energy+.23*self.aggression+.23*abs(angles[self.slot]-focus)/155+.004*min(200,t-self.last)+.72*self.alert+self.rng.uniform(-.09,.09)
 def choose(self,t,defender):
  options={'drive':.46+.32*(1-defender.energy),'vault':.39+.31*self.energy,'cyclone':.45+.18*self.aggression,'comet':.34+.33*self.energy}
  return max(options,key=lambda k:options[k]+self.rng.uniform(-.2,.2)-.42*(k==self.style)-.6*(k=='comet' and t-self.last<95))
 def defend(self,t,a):
  if a.alert:return 'counter' if a.slot>=2 and self.energy>.43 and t<458 else 'block'
  options={'evade':.14+.55*(1-self.energy)+.18*(a.style=='comet'),'block':.49+.16*self.energy}
  if a.slot>=2 and self.energy>.38 and t<458:options['counter']=.21+.39*self.aggression+.26*self.energy+.19*(1-a.energy)
  return max(options,key=lambda k:options[k]+self.rng.uniform(-.2,.2))
 def evaluate(self,t,teams,guards,travels):
  # Score the current opponent and walkable alternatives from this agent's viewpoint.
  old=self.group;origin=pos(old,self.slot);near=[]
  for g,team in enumerate(teams):
   if races[self.id]==races[starts[g]] or g==old or len(team)>=4 or length(center(g)-center(old))>6.6:continue
   for k in range(4):
    if any(v.slot==k for v in team):continue
    dest=pos(g,k);u=dest-origin;dist=length(u)
    if dist>6.25:continue
    def clear(q):return length(origin+u*min(1,max(0,((q-origin)@u)/(u@u)))-q)
    if any(clear(center(h))<1.44 for h in range(9)):continue
    if any(clear(pos(v.group,v.slot))<1.06 for w in teams for v in w if v!=self):continue
    if any(t<m['arrive']+12 and min(clear(pos(*m['from'])),clear(pos(*m['to'])))<1.8 for m in travels):continue
    wait=(len(teams[old])-len(team))*.28
    weak=.66*(guards[old].energy-guards[g].energy)
    flank=.19*abs(angles[k]-guards[g].focus)/155
    gain=wait+weak+flank+self.roam+.0018*min(130,t-self.last)-.096*dist
    near.append((gain,g,k,dist,dict(crowding=wait,fatigue=weak,flank=flank,distance_cost=dist*.096)))
  return max(near,default=None)
def run(enabled=True):
 teams=[];guards=[];log=[];moves=[];initial={}
 for g,N in enumerate(sizes):
  guard=Agent(starts[g],g,-1);guard.focus=0;guards.append(guard)
  group=[Agent(starts[g]+i+1,g,k) for i,k in enumerate({2:[2],3:[0,3],4:[0,1,3],5:[0,1,2,3]}[N])]
  teams.append(group)
  for a in group:initial[a.id]=(g,a.slot)
 agents=sorted([a for w in teams for a in w],key=lambda a:a.id)
 for t in range(DURATION*30-30):
  for a in agents+guards:a.energy=min(1.,a.energy+.0063)
  for a in agents:
   if not enabled or t<a.watch or t<a.cool or a.alert or a.moves>=2 or t>390:continue
   a.watch=t+a.rng.randrange(11,25)
   old=a.group;slot=a.slot
   if len(teams[old])<2 or t<a.ready or a.used==0 or t-a.last<44:continue
   choice=a.evaluate(t,teams,guards,moves)
   if not choice or choice[0]<.22:continue
   gain,g,k,dist,why=choice
   steps=int(math.ceil(dist/.43))+3
   end=t+steps*6
   if end>461:continue
   teams[old].remove(a);teams[g].append(a)
   moves.append(dict(id=a.id,depart=t,arrive=end,steps=steps,**{'from':[old,slot],'to':[g,k]},old=starts[old],new=starts[g],distance_m=dist,gain=gain,terms=why))
   a.moves+=1;a.cool=end+95;a.arrival=end;a.group=g;a.slot=k;a.alert=True;a.ready=end+10
   a.energy=max(.3,a.energy-dist*.036)
  for g,d in enumerate(guards):
   if t<d.ready:continue
   candidates=teams[g];scores=[a.bid(t,d.focus) for a in candidates]
   if max(scores)<.43:continue
   a=candidates[scores.index(max(scores))]
   s=a.choose(t,d);a.style=s
   f=t+{'drive':19,'vault':23,'cyclone':24,'comet':26}[s]
   if f>512:continue
   kind=1 if a.slot<2 else 2
   defense=d.defend(t,a)
   h=a.rng.choice([1.24,1.34,1.38] if kind==1 else [1.35,1.42,1.47])
   v=a.rng.choice([2.45,2.9,3.25])
   row=dict(group=g,frame=f,attacker=a.id,defender=d.id,slot=a.slot,energy=[a.energy,d.energy],attack=s,defense=defense,side=kind,y=h,v=v,new_target=a.alert)
   a.alert=False;a.last=f;a.used+=1;d.focus=angles[a.slot]
   a.energy-=.31 if s=='drive' else .41
   d.energy-=dict(counter=.43,block=.19,evade=.07)[defense]
   d.ready=f+a.rng.randint(4,12)
   if defense=='counter':
    row['reply']=f+d.rng.randint(17,21);d.ready=row['reply']+9;a.energy-=.1
   elif kind==1 and defense=='block' and a.energy>.41 and a.rng.random()<.45 and f<484:
    f+=a.rng.randint(16,21);row['follow']=f;a.last=f;d.ready=f+8;a.energy-=.2;d.energy-=.14
   a.ready=max(f+37,d.ready+20)
   log.append(row)
 return initial,log,moves
if __name__=='__main__':
 initial,log,moves=run()
 print(len(log),len(moves))
 for m in moves:
  print(m['id'],m['depart'],m['arrive'],m['old'],m['new'],next((r['frame'] for r in log if r['attacker']==m['id'] and r['frame']>m['arrive']),None))
