"""Independent construction via vertex masks and a degree-based symmetry test."""
from pathlib import Path
import csv
from itertools import combinations,permutations
base=Path(__file__).resolve().parent
def read(n):
 with (base/n).open() as f:return list(csv.reader(f))[1:]
V=(1,2,4);E=(3,5,6)
U=[]
for s in (3,5,6,7):
 for r in (1,2,3,4,5,6,7):
  edges=[e for j,e in enumerate(E) if r>>j&1]
  if s!=edges[0]|edges[-1]:continue
  for a in range(1,8):
   if a&s!=a:continue
   deg=lambda i:sum(bool(i&e) for e in edges)
   valid=all(deg(i)!=deg(j) or bool(a&i)==bool(a&j) for i,j in combinations([i for i in V if i&s],2))
   U.append((s,a,r,valid))
assert len(U)==37
def stats(m,j):return tuple(sum(int(bool(x[j]&i)) for x in m)for i in V)
def permute(p):
 order=[V.index(i) for i in p]
 return order,order,[E.index(i|j) for i,j in combinations(p,2)]
perms=list(map(permute,permutations(V)))
def norm(w):
 return min(tuple(tuple(x[i] for i in order) for x,order in zip(w,t)) for t in perms)
for row in read('summary.csv'):
 k,mode=row[0].split('_')
 D=[m for m in combinations(U,int(k)) if all(any(a&i for _,a,_,_ in m) for i in V) and all(dict(all=True,tree=r!=7,full=s==a,symmetric=h)[mode] for s,a,r,h in m)]
 P=[tuple(stats(m,j) for j in range(3))for m in D]
 assert list(map(int,row[1:]))==[len(D),len(set(P))]+[len({p[:i]+p[i+1:] for p in P})for i in range(3)]
 if mode in ('symmetric','all'):
  if mode=="all":print("unrestricted",k,len({(norm(p),sum(s==a for s,a,_,_ in m))for m,p in zip(D,P)}))
  iso=next(t for t in read('isomorphism.csv') if t[:2]==[k,str(int(mode=='symmetric'))])
  def cm(m):
   return min(tuple(sorted(tuple(tuple((state[j]>>i)&1 for i in perm) for j,perm in enumerate(t)) for state in m))for t in perms)
  assert list(map(int,iso[2:]))==[len(set(map(cm,D))),len(set(map(norm,P)))]+[len({norm(tuple(x if j!=i else (0,0,0) for j,x in enumerate(p)))for p in P}) for i in range(3)]
  if mode=='symmetric' and k=='3':
   assert len({(norm(p),sum(s==a for s,a,_,_ in m))for m,p in zip(D,P)})==61
 print(row[0],'OK')
H=[u for u in U if u[-1]]
assert len(H)==13
for k,*expected in read('depth.csv'):
 D=[m for m in combinations(H,int(k)) if all(any(a&i for _,a,_,_ in m)for i in V)]
 P=[norm(tuple(stats(m,j) for j in range(3))) for m in D]
 assert list(map(int,expected))==[len(set(map(cm,D))),len(set(P)),len({(p,sum(s==a for s,a,_,_ in m))for p,m in zip(P,D)})]
print('depth 1-13 OK')
