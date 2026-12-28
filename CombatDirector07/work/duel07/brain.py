"""Decisions use local clocks and state, no attack timeline."""
import random,json,math
def decide(g,count,bearings,start,low=False):
 class Fighter:
  def __init__(self,i):
   self.id=start+i
   self.rng=random.Random(724+71*self.id)
   self.aggression=self.rng.uniform(.43,.97)
   self.energy=self.rng.uniform(.72,1.)
   if low and i==0:self.energy=.1
   self.ready=self.rng.randint(0,11)
   self.next=0; self.used=0;self.last=-150;self.style=''
  def update(self):
   self.energy=min(1,self.energy+.0063)
  def bid(self,t,focus,angle):
   if t<self.ready or self.energy<.28:return -1
   exposed=abs(angle-focus)/155
   return (.5*self.energy+.21*self.aggression+.20*exposed+.003*min(200,t-self.last)
          -.08*self.used+self.rng.uniform(-.08,.08))
  def choose(self,space,fatigue):
   offers={'drive':.47+.29*fatigue,'vault':.46+.26*self.energy,'cyclone':.49+.19*self.aggression,'comet':.35+.37*self.energy}
   return max(offers,key=lambda key:offers[key]+self.rng.uniform(-.23,.23)-.55*(key==self.style)-.6*(key=='comet' and not space))
  def defend(self,kind,enemy,t):
   score={'evade':.18+.52*(1-self.energy)+.22*(enemy.style=='comet'),'block':.46+.14*self.energy}
   if kind==2 and self.energy>.37 and t<242:
    score['counter']=.20+.40*self.aggression+.31*self.energy+.22*(1-enemy.energy)
   return max(score,key=lambda k:score[k]+self.rng.uniform(-.20,.20))
 actors=[Fighter(i) for i in range(count)]
 d=actors[0];free=0;focus=0;log=[];events=[];replies={};moves={};chains=[]
 for t in range(272):
  for a in actors:a.update()
  if t<free:continue
  bids=[a.bid(t,focus,bearings[j]) for j,a in enumerate(actors[1:])]
  if max(bids)<.54:continue
  idx=bids.index(max(bids));a=actors[idx+1];kind=1 if bearings[idx]<0 else 2
  style=a.choose(t-a.last>92,1-d.energy);a.style=style
  frame=t+{'drive':18,'vault':23,'cyclone':24,'comet':26}[style]
  if frame>283:break
  h=frame/30
  defense=d.defend(kind,a,t)
  height=a.rng.choice([1.23,1.34,1.38] if kind==1 else [1.35,1.42,1.47])
  speed=a.rng.choice([2.45,2.9,3.25])
  events.append((h,idx,kind,height,speed))
  moves[h]=(style,defense)
  log.append(dict(group=g,decision=t,frame=frame,attacker=a.id,defender=d.id,energy=[round(a.energy,3),round(d.energy,3)],bids=[round(x,3) for x in bids],attack=style,defense=defense,side=kind))
  a.energy-=.29 if style=='drive' else .42
  a.used+=1;a.last=frame;focus=bearings[idx]
  d.energy-=dict(counter=.43,evade=.09,block=.19)[defense]
  free=frame+a.rng.randint(3,12)
  if defense=='counter':
   reply=frame+d.rng.randint(17,21)
   replies[h]=(reply/30,idx)
   log[-1]['reply']=reply
   free=reply+8
   a.energy-=.13
  if kind==1 and defense=='block' and a.energy>.39 and a.rng.random()<.40+.33*a.aggression and frame<255:
   h2=(frame+a.rng.randint(16,21))/30
   events.append((h2,idx,kind,1.27,2.45))
   moves[h2]=('follow','block')
   log[-1]['follow']=round(h2*30)
   chains.append((h,h2,idx,height,1.27))
   frame=round(h2*30);a.energy-=.22;d.energy-=.14;free=frame+7
  a.ready=max(frame+36,free+19)
  if count==2:a.ready=max(frame+32,free+11)
 return events,moves,replies,chains,log
