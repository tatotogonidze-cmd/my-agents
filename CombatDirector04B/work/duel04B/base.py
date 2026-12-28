from pathlib import Path
import numpy as np, math, csv,json,sys
d=Path(__file__).parent;out=d.parents[1]/'outputs/CombatDirector04B'
V=lambda *p:np.array(p,float)
X,Y,Z=np.eye(3)
def length(v):return math.sqrt(v@v)
def unit(v):return v/max(length(v),1e-10)
def ease(a,b,t):
 x=max(0,min(1,(t-a)/(b-a)))
 return x*x*(3-2*x)
def keys(t,*k):
 for (a,p),(b,q) in zip(k,k[1:]):
  if t<=b:return p+(q-p)*ease(a,b,t)
 return k[-1][1]
def arm(a,b,pole,l,m,log):
 v=b-a;r=length(v);u=unit(v);q=unit(pole-u*(u@pole))
 along=(l*l-m*m+r*r)/(2*r)
 log.append(r-l-m)
 return a+along*u+q*math.sqrt(max(0,l*l-along*along))
