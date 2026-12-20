from itertools import product
from collections import Counter
D=(0,1,2,3,3,2,1,0)
def support(r):return tuple(i for i in (4,2,1) if any(r[x]!=r[x^i] for x in range(8)))
L=[f for f in product((0,1),repeat=8) if len(support(f))<=2]
print(len(L))
P=[(1,2,3,0),(1,0,2,3)]
T=[[],[]]
for a,b,c in product(L,repeat=3):
 g=tuple(4*x+2*y+z for x,y,z in zip(a,b,c))
 for j in range(2):
  if all(D[g[x]]==P[j][D[x]] for x in range(8)):T[j].append(g)
for t in T:print(len(t),t[:6])
U=[[],[]]
for a,b,c in product(L,repeat=3):
 g=tuple(4*x+2*y+z for x,y,z in zip(a,b,c))
 for j in range(2):
  if all((D[g[x]]==0)==(P[j][D[x]]==0) for x in range(8)):U[j].append(g)
print([len(u) for u in U])
def deps(g):
 return tuple(support(tuple((v&b)>0 for v in g)) for b in (4,2,1))
def coupled(gs):
 return all(any(i in row and b not in S for g in gs for b,row in zip((4,2,1),deps(g)) for i in S) for S in [{1},{2},{4},{1,2},{1,4},{2,4}])
print('coupled',Counter((coupled(gs),len(set(gs[0])),len(set(gs[1]))) for gs in product(*T)))
for gs in product(*T):
 if all(coupled([g]) for g in gs):print(gs,list(map(deps,gs)));break
import csv
def test(gs,length):
 for word in product(range(2),repeat=length):
  for i in range(8):
   x=i;q=D[i]
   for j in word:x=gs[j][x];q=P[j][q]
   if (D[x]==0)!=(q==0):return False
 return True
m2=[gs for gs in product(*U) if test(gs,2)]
m3=[gs for gs in m2 if test(gs,3)]
assert set(m3)==set(product(*T))
print('total',len(L)**6,'quiet',len(T[0])*len(L)**3,'one',len(U[0])*len(U[1]),'two',len(m2),'three',len(m3))
print('each',sum(all(coupled([g]) for g in gs) for gs in m3))
print('each all',sum(all(coupled([g]) and all(len(j)==2 for j in deps(g)) for g in gs) for gs in m3))
with open('rules.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['A','B','joint','each','rank_A','rank_B'])
 for a,b in sorted(m3):
  w.writerow([''.join(map(str,g)) for g in (a,b)]+[int(coupled((a,b))),int(coupled([a]) and coupled([b])),len(set(a)),len(set(b))])
for gs in m2:
 if gs not in m3:print('short',gs);break
