from pathlib import Path
import numpy as np
d=Path(__file__).parent
P=np.load(d/'poses.npy')
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
for side in range(2):
 p=P[:,side];w=p[:,14];a=p[:,3];u=unit(p[:,16]-w)
 v=unit(w-a);L=np.linalg.norm(w-a,axis=1)
 h=(L**2+.326**2-.344**2)/(2*L)
 mid=a+h[:,None]*v;R=np.sqrt(.326**2-h*h)
 ref=np.array([0,-1,.95]);A=unit(np.cross(ref,v));B=np.cross(v,A)
 theta=np.arange(144)*2*np.pi/144
 cand=mid[:,None,:]+R[:,None,None]*(np.cos(theta)[None,:,None]*B[:,None,:]+np.sin(theta)[None,:,None]*A[:,None,:])
 dot=((w[:,None,:]-cand)*u[:,None,:]).sum(2)/.344
 score=3*(dot-.16)**2+6000*np.maximum(abs(dot)-.475,0)**2+1.8*(1-np.cos(theta))+40000*np.maximum(.216-cand[:,:,2],0)**2
 score+=5000*np.maximum(.207-np.linalg.norm(cand-p[:,None,1],axis=2),0)**2
 if side==0:score=6*(1-np.cos(theta)) + 10000*np.maximum(.247-cand[:,:,2],0)**2+8000*np.maximum(.22-np.linalg.norm(cand-p[:,None,1],axis=2),0)**2
 score[[0,-1]]+=(1-np.cos(theta-theta[score[0].argmin()]))*1e7
 prev=[];val=score[0].copy()
 for i in range(1,len(p)):
  step=((cand[i-1,:,None,:]-cand[i,None,:,:])**2).sum(2)
  z=val[:,None]+step*1.3e5
  prev.append(z.argmin(0));val=z.min(0)+score[i]
 path=[val.argmin()]
 for links in prev[::-1]:path.append(links[path[-1]])
 angles=np.unwrap(theta[path[::-1]])
 print('seam',angles[0],angles[-1])
 weights=np.hanning(27);weights/=weights.sum()
 angles=np.angle(np.convolve(np.pad(np.exp(1j*angles),(13,13),mode='wrap'),weights,'valid'))
 angles[-1]=angles[0]
 p[:,13]=mid+R[:,None]*(np.cos(angles)[:,None]*B+np.sin(angles)[:,None]*A)
 if side==0:
  h=unit(w-p[:,13]);dot=(h*u).sum(1)
  print('block angle',dot[288:314:4])
  new=np.clip(dot,-.44,.44)[:,None]
  v2=unit(u-h*dot[:,None])*np.sqrt(1-new*new)+h*new
  p[:,15]=w-.09*v2;p[:,16]=w+.51*v2
 print('maxspeed',np.linalg.norm(np.diff(p[:,13],axis=0),axis=1).max()*240,'minZ',p[:,13,2].min())
P[::4].astype('<f4').tofile(d/'poses.bin');np.save(d/'poses.npy',P)