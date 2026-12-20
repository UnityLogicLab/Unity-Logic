import numpy as np
from scipy.sparse.csgraph import connected_components
from itertools import combinations
import sys
N=32
def switch(A,E,p,C=None):
 i,j,f=p
 a,b=E[i];c,d=E[j,::1-2*f]
 if len({a,b,c,d})!=4 or A[a,c] or A[b,d]:return False
 if C is not None and C[a,c]+C[b,d]<=C[a,b]+C[c,d]:return False
 A[a,b]=A[b,a]=A[c,d]=A[d,c]=0
 A[a,c]=A[c,a]=A[b,d]=A[d,b]=1
 if connected_components(A,directed=False,return_labels=False)!=1:
  A[a,b]=A[b,a]=A[c,d]=A[d,c]=1
  A[a,c]=A[c,a]=A[b,d]=A[d,b]=0
  return False
 E[i]=a,c;E[j]=b,d
 return True
def rhs(t,A,w,K):
 s=np.sin(t);c=np.cos(t)
 return w+K/4*(c*(A@s[...,None])[...,0]-s*(A@c[...,None])[...,0])
def advance(t,A,w,K,dt,steps):
 for _ in range(steps):
  t=t+dt*rhs(t+dt/2*rhs(t,A,w,K),A,w,K)
 return t
def run(seed,K,dt=.1):
 r=np.random.default_rng(seed)
 w=r.uniform(.75,1.25,N);t=r.uniform(-np.pi,np.pi,N)
 E=np.array([(i,(i+d)%N) for i in range(N) for d in (1,2)])
 A=np.zeros((N,N))
 for i,j in E:A[i,j]=A[j,i]=1
 for p in r.integers([64,64,2],size=(500,3)):switch(A,E,p)
 P=r.integers([64,64,2],size=(400,6,3))
 A=np.tile(A,(4,1,1));E=np.tile(E,(4,1,1));t=np.tile(t,(4,1))
 C=np.zeros((4,N,N));hist=[];states=[];sw=[]
 for j in range(600):
  if j%10==0:hist.append(A.astype('int8'))
  states.append(t)
  t=advance(t,A,w,np.array([K,K,K,0])[:,None],dt,round(1/dt))
  C=.95*C+.05*np.cos(t[:,:,None]-t[:,None,:])
  n=m=0
  if 100<=j<500:
   for p in P[j-100]:
    n+=switch(A[0],E[0],p,C[0]);m+=switch(A[3],E[3],p,C[3])
   for _ in range(n):
    while not switch(A[1],E[1],r.integers([64,64,2])):pass
  sw.append((n,m))
 return w,hist,states,sw
if __name__=='__main__':
 from multiprocessing import Pool
 def job(arg):return run(*arg)
 with Pool(4) as pool:
  for K in [.32,.16,.64]:
   for dt in ([.1,.05] if K==.32 else [.1]):
    R=pool.map(job,[(s,K,dt) for s in range(32 if dt==.1 else 8)])
    np.savez_compressed(f'sim{K}_{dt}.npz',**dict(zip(['w','A','t','sw'],map(np.array,zip(*R)))))
