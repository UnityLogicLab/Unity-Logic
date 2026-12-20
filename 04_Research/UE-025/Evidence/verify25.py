"""Check model coverage by orbit expansion, laws by enumeration, free parameters by directed-edge orbits."""
from pathlib import Path
from itertools import combinations,permutations,product
from fractions import Fraction as F
from math import factorial
import csv
root=Path(__file__).resolve().parent
def read(file):
 with (root/file).open()as f:return list(csv.DictReader(f))
allrows=read('models.csv')
for n in range(2,6):
 V=range(n);pairs=list(combinations(V,2));seen=set()
 for row in allrows:
  if int(row['n'])!=n:continue
  g,c=int(row['graph']),int(row['partition'])
  E={e for j,e in enumerate(pairs) if g>>j&1}
  assert all(any((s>>i&1)!=(s>>j&1)for i,j in E)for s in range(1,2**n-1))
  D={e for e in pairs if (c>>e[0]&1)!=(c>>e[1]&1)}
  def perm(p,T):return frozenset(tuple(sorted((p[i],p[j])))for i,j in T)
  orb=set();sym=[]
  for p in permutations(V):
   u=perm(p,E);v=perm(p,D);orb.add((u,v))
   if u==E and v==D:sym.append(p)
  assert seen.isdisjoint(orb)
  seen.update(orb);assert len(sym)==int(row['group']) and len(sym)*len(orb)==factorial(n)
  N=[[j for j in V if tuple(sorted((i,j)))in E]for i in V]
  det=sum(all(t[p[i]]==p[t[i]] for p in sym for i in V)for t in product(*N))
  assert det==int(row['deterministic'])
  arc={min((p[i],p[j])for p in sym)for i in V for j in N[i]}
  verts={min(p[i]for p in sym)for i in V}
  assert len(arc)-len(verts)==int(row['dimension'])
 connected=0
 for code in range(1<<len(pairs)):
  E=[e for j,e in enumerate(pairs) if code>>j&1]
  connected+=all(any((s>>i&1)!=(s>>j&1)for i,j in E)for s in range(1,2**n-1))
 assert len(seen)==connected*2**(n-1)
 print(n,'labelled structures',len(seen),'OK')
for r in read('summary.csv'):
 L=[m for m in allrows if m['n']==r['n'] and (r['kind']=='all' or (m['partition']=='0')==(r['kind']=='one'))]
 v=[(int(m['deterministic']),int(m['dimension']))for m in L]
 assert list(map(int,list(r.values())[2:]))==[len(v),sum(t==0 for t,d in v),sum(t==1 for t,d in v),sum(t>1 for t,d in v),sum(d==0 for t,d in v),sum(d>0 for t,d in v),sum(t==1 and d>0 for t,d in v)]
with (root/'square.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow(['p','state','a','b','c','d'])
 for p in [F(1,4),F(1,2),F(3,4)]:
  M=[[p if i^j==1 else 1-p if i^j==3 else F(0) for j in range(4)]for i in range(4)]
  assert all(sum(row)==1 for row in M) and all(sum(col)==1 for col in zip(*M))
  assert all(M[i][j]==M[j][i]for i in range(4)for j in range(4))
  for i,row in enumerate(M):w.writerow([p,'abcd'[i],*row])
print('summary and square OK')
