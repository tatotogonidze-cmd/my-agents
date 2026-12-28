import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from base import *
def norm(x):return np.linalg.norm(x,axis=-1,keepdims=True)
def U(x):return x/np.maximum(norm(x),1.e-9)
def adapt(p,ev,races,starts):
 old=p.copy();r=np.array(races)
 dy=np.array([0,.094,-.174])[r,None]
 height=dy+np.array([0,.048,-.057])[r,None]
 spine=U(p[:,:,1]-p[:,:,0])
 shift=dy*p[:,:,20]+spine*(height-dy)
 for j in (0,7,10):p[:,:,j]+=dy*p[:,:,20]
 for j in (1,2,3,4):p[:,:,j]+=shift
 side=U(old[:,:,3]-old[:,:,4])*np.array([0,.048,.011])[r,None]
 p[:,:,3]+=side;p[:,:,4]-=side
 offset=np.stack([shift.copy(),shift.copy()])
 T=np.arange(len(p))/60
 for t,g,i,j,k,J in sorted(ev):
  weight=np.clip((.35-abs(T-t))/.31,0,1)[:,None]
  weight=weight**2*(3-2*weight)
  target=(height[i]+height[j])*.5*Y
  for a,hand in [(i,1),(j,k-1)]:
   v=offset[hand,:,a]
   v+=weight*(target-v)
 p[:,:,6]+=offset[0]
 for j in [14,15,16]:p[:,:,j]+=offset[1]
 p[:,:,15]=p[:,:,14]-(p[:,:,16]-p[:,:,14])*(.041/.7)
 lengths={}
 for a,b,c in [(3,13,14),(4,5,6),(7,8,9),(10,11,12)]:
  vec=p[:,:,c]-p[:,:,a];u=U(vec)
  pole=old[:,:,b]-(old[:,:,a]+old[:,:,c])/2
  pole=U(pole-u*(pole*u).sum(-1,keepdims=True))
  L=np.array([max(([.339,.36,.33] if a<7 else [.47,.52,.395])[z],norm(vec[:,r==z]).max()/2+.002) for z in range(3)])
  lengths[b]=L.tolist()
  p[:,:,b]=(p[:,:,a]+p[:,:,c])/2+pole*np.sqrt(L[r,None]**2-(norm(vec)/2)**2)
 print(lengths)
 (out/'roster.json').write_text(json.dumps(dict(race_by_id=races,key=['human','orc','dwarf'],guards=starts,segment_lengths_m=lengths),indent=2))
if __name__=='__main__':
 from brain import races,starts
 p=np.load(d/'raw.npy')
 adapt(p,[[t,int(g),int(i),int(j),int(k),J] for t,g,i,j,k,J in np.loadtxt(out/'events.csv',delimiter=',',skiprows=1)],races,starts)
 np.save(d/'arena.npy',p);p.astype('<f4').tofile(d/'arena.bin')