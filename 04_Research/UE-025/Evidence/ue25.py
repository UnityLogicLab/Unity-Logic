"""UE-025. Connected simple graphs with a partition into one or two anonymous classes."""
from itertools import permutations,combinations,product
from pathlib import Path
from math import prod
from collections import Counter
import csv
root=Path(__file__).resolve().parent
def save(name,cols,data):
 with (root/name).open('w',newline='')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(data)
rows=[];out=[]
def summarize(L):
 return [len(L),sum(x[4]==0 for x in L),sum(x[4]==1 for x in L),sum(x[4]>1 for x in L),sum(x[5]==0 for x in L),sum(x[5]>0 for x in L),sum(x[4]==1 and x[5]>0 for x in L)]
for n in range(2,6):
 V=range(n);P=list(permutations(V));edges=list(combinations(V,2));seen=set()
 for g in range(1,2**len(edges)):
  if g in seen:continue
  E={e for i,e in enumerate(edges) if (g>>i)&1}
  N=[{y for y in V if tuple(sorted((x,y)))in E}for x in V]
  S={0}
  for _ in V:S|=set.union(*(N[x]for x in S))
  if len(S)<n:continue
  H=[]
  for p in P:
   gp=sum(1<<edges.index(tuple(sorted((p[x],p[y])))) for x,y in E)
   seen.add(gp)
   if gp==g:H.append(p)
  done=set()
  for c in range(1<<(n-1)):
   if c in done:continue
   A=[]
   for p in H:
    b=sum(1<<p[i]for i in V if c>>i&1)
    b=min(b,(1<<n)-1-b);done.add(b)
    if b==c:A.append(p)
   sizes=[];dim=0
   for x in V:
    if min(p[x]for p in A)!=x:continue
    stabilizer=[p for p in A if p[x]==x]
    orbits={tuple(sorted({p[y]for p in stabilizer}))for y in N[x]}
    sizes.append(sum(len(o)==1 for o in orbits))
    dim+=len(orbits)-1
   rows.append([n,g,c,len(A),prod(sizes),dim,' '.join(map(str,sizes))])
 for kind in ('all','one','two'):
  L=[r for r in rows if r[0]==n and (kind=='all' or (r[2]==0)==(kind=='one'))]
  out.append([n,kind,*summarize(L)])
print(*out,sep='\n');print('total',summarize(rows))
print('one',summarize([r for r in rows if not r[2]]))
print('two',summarize([r for r in rows if r[2]]))
save('models.csv','n graph partition group deterministic dimension fixed_choices',rows)
save('summary.csv','n kind models no_rule unique_rule many_rules unique_probability many_probability unique_rule_many_probability',out)
