from itertools import combinations, permutations
from collections import Counter
import numpy as np,csv
def det(a):
 if len(a)==0:return 1
 return sum((-1)**j*x*det([r[:j]+r[j+1:] for r in a[1:]]) for j,x in enumerate(a[0]) if x)
counts=Counter();err=0
with open('net.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['n','edge_mask','edges','k','lambda2','lambdaMax','rho','gain12','status'])
 for n in range(2,6):
  E=list(combinations(range(n),2));I=np.eye(n);P=I-np.ones((n,n))/n
  for mask in range(1<<len(E)):
   L=np.zeros((n,n),int);edges=[]
   for j,(a,b) in enumerate(E):
    if mask>>j&1:
     edges.append(str(a)+str(b));L[a,a]+=1;L[b,b]+=1;L[a,b]=L[b,a]=-1
   connected=det(L[1:,1:].tolist())>0
   lam=np.linalg.eigvalsh(L)
   for i in range(25):
    k=i/20
    r=max(abs(1-k*lam[1:]))
    B=40*np.eye(n,dtype=int)-i*L
    stable=i>0 and connected and all(det(B[:m,:m].tolist())>0 for m in range(1,n+1))
    assert stable==(r<1-1e-9)
    X=P.copy()
    for _ in range(12):
     old=X.copy()
     for e in edges:
      a,b=map(int,e);delta=k*(old[b]-old[a]);X[a]+=delta;X[b]-=delta
    g=np.linalg.svd(X,compute_uv=False)[0]
    err=max(err,abs(g-r**12)/max(1,r**12))
    assert np.isclose(g,r**12,rtol=1e-9,atol=1e-10)
    s='decay' if stable else 'growth' if r>1+1e-9 else 'neutral'
    counts[s]+=1;w.writerow([n,mask,' '.join(edges),k,lam[1],lam[-1],r,g,s])
print(sum(counts.values()),counts,err)
with open('pair.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['k','multiplier','max_next_abs','invariant','d0_to_d8'])
 for i in range(25):
  a=10-i
  peak=max(abs(a*d+u) for d in (-1,1) for u in (-4,4))
  assert (peak<=10)==(4<=i<=16)
  w.writerow([i/20,a/10,peak/10,peak<=10,' '.join(str((a/10)**t) for t in range(9))])
print('numpy',np.__version__)
