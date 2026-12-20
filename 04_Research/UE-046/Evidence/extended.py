import numpy as np
from simulate import switch,advance
def more(seed):
 r=np.random.default_rng(9000+seed)
 w=W[seed];A=G[seed,50,0].astype(float);t=T[seed,500,0].copy()
 E=np.argwhere(np.triu(A,1))
 C=np.zeros_like(A)
 for v in T[seed,1:501,0]:C=.95*C+.05*np.cos(v[:,None]-v[None,:])
 hist=[];states=[]
 for j in range(300):
  if j%10==0:hist.append(A.astype('int8'))
  states.append(t)
  t=advance(t,A,w,.32,.1,10)
  C=.95*C+.05*np.cos(t[:,None]-t[None,:])
  for p in r.integers([64,64,2],size=(6,3)):switch(A,E,p,C)
 return hist,states
z=np.load('sim0.32_0.1.npz');W=z['w'];G=z['A'];T=z['t']
A,t=zip(*(more(i) for i in range(32)))
np.savez_compressed('continued.npz',A=A,t=t)
