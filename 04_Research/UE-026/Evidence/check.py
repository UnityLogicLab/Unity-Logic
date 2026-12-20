from itertools import product
from functools import lru_cache
from collections import Counter
import csv
@lru_cache(None)
def codes(k):
 return [tuple([0,*t]) for t in product(range(2),repeat=k-1) if any(t)]
@lru_cache(None)
def test(m,n,E):
 total=lost=0
 for a in codes(m):
  for b in codes(n):
   total+=1
   lost+=len({(a[i],b[j]) for i,j in E})==4
 predicted=any(all(len({j for i,j in E if a[i]==v})>=2 for v in (0,1)) for a in codes(m))
 assert predicted==(lost>0)
 dep=len(E)<m*n
 assert total>0 and dep==(lost<total)
 return dep,total,lost
def run(n):
 states=list(product(range(2),repeat=n));stats=Counter()
 cuts=[([i for i in range(n) if mask>>i&1],[i for i in range(n) if not mask>>i&1]) for mask in range(1,2**n-1,2)]
 with open(f'n{n}.csv','w',newline='') as out:
  w=csv.writer(out);w.writerow(['mask','size','dependent_cuts','tests_on_dependent_cuts','hidden','vulnerable_cuts'])
  for mask in range(1,1<<len(states)):
   S=[s for i,s in enumerate(states) if mask>>i&1]
   if any(len(set(t))==1 for t in zip(*S)):continue
   stats['active']+=1
   count=tests=hidden=vul=0
   for A,B in cuts:
    def proj(I):return [tuple(s[i] for i in I) for s in S]
    a,b=proj(A),proj(B)
    x,y=sorted(set(a)),sorted(set(b))
    E=tuple(sorted((x.index(i),y.index(j)) for i,j in zip(a,b)))
    dep,k,l=test(len(x),len(y),E)
    stats['all_tests']+=k
    if dep:
     count+=1;tests+=k;hidden+=l;vul+=l>0
   w.writerow([mask,len(S),count,tests,hidden,vul])
   if count==len(cuts):
    stats['whole']+=1;stats['robust']+=hidden==0;stats['all_vulnerable']+=vul==count
    stats['tests_whole']+=tests;stats['hidden_whole']+=hidden
 print(n,dict(stats))
for n in (2,3,4):run(n)
