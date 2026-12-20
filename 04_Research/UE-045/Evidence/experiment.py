import numpy as np, itertools, csv
from scipy.sparse.csgraph import connected_components
N=32
S=48
g=np.array([np.random.default_rng(s).uniform(18,22,N) for s in range(S)])
x=w=np.full_like(g,.5)
def rhs(x,w):
 z=x*w
 u=.998*z+.002*(.8*z.reshape(S,4,8).mean(2).repeat(8,1)+.2*z.mean(1,keepdims=True))
 return (1-x)*(.04+g*u*u)-x,.02*(1-w-4*x*w)
history=[]
for j in range(48000):
 if j>=44400 and j%5==0:history.append(x.copy())
 a,b=rhs(x,w);a,b=rhs(x+.025*a,w+.025*b)
 x,w=x+.05*a,w+.05*b
history=np.array(history)
np.save('history.npy',history)
def adapt(A,C,rng,steps):
 E=np.argwhere(np.triu(A,1))
 ok=0
 for i,j,flip in rng.integers([64,64,2],size=(steps,3)):
  a,b=E[i];c,d=E[j,::1-2*flip]
  if len({a,b,c,d})<4 or A[a,c] or A[b,d]:continue
  if C is not None and C[a,c]+C[b,d]<=C[a,b]+C[c,d]:continue
  A[a,b]=A[b,a]=A[c,d]=A[d,c]=0
  A[a,c]=A[c,a]=A[b,d]=A[d,b]=1
  if connected_components(A,directed=False,return_labels=False)!=1:
   A[a,b]=A[b,a]=A[c,d]=A[d,c]=1
   A[a,c]=A[c,a]=A[b,d]=A[d,b]=0
   continue
  E[i]=[a,c];E[j]=[b,d];ok+=1
 assert (A.sum(0)==4).all() and not A.trace() and np.array_equal(A,A.T)
 return ok
def probe(A,X,k):
 init=X.copy();prev=np.zeros_like(X)
 for step in range(1,101):
  y=(X@A>=k).astype('int8')
  if np.array_equal(y,prev) and step>1:break
  prev,X=X,y
 else:raise RuntimeError
 stable=(X==y).all(1)
 live=X.any(1);novel=((X>init).any(1))
 return [live.sum(),(stable&live).sum(),(stable&live&novel).sum(),(live&~stable).sum(),len(np.unique(X[stable&live],axis=0)),step]
def starts(m):
 return np.eye(N,dtype='int8')[np.array(list(itertools.combinations(range(N),m)))].sum(1,dtype='int8')
P=starts(2);Q=starts(3)
graphs=[]
with open('results.csv','w') as f:
 out=csv.writer(f);out.writerow('seed stage swaps correlation triangles start threshold live fixed new_fixed period2 distinct_fixed steps'.split())
 for s in range(S):
  r=np.random.default_rng(1000+s)
  A=np.zeros((N,N),dtype='int8')
  for i in range(N):
   for j in [1,2]:A[i,(i+j)%N]=A[(i+j)%N,i]=1
  adapt(A,None,r,600)
  C=np.corrcoef(history[:,s].T)
  B=A.copy();D=A.copy()
  probes=[(P,2),(Q[r.choice(len(Q),496,False)],2),(P,3)]
  for stage,G,n in [('base',A,0),('early',B,200),('late',B,1800),('control',D,2000)]:
   accepted=adapt(G,None if stage=='control' else C,r,n)
   graphs.append(G.copy())
   for X,k in probes:out.writerow([s,stage,accepted,(C*G).sum()/128,int(np.trace(G@G@G))//6,int(X[0].sum()),k,*probe(G,X,k)])
np.save('graphs.npy',graphs)
