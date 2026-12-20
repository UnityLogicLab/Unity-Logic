from itertools import combinations,permutations
from functools import lru_cache
from math import factorial
from collections import Counter
import csv

def connected(V,E):
 V=set(V);seen={min(V)}
 while True:
  prev=len(seen)
  for a,b in E:
   if a in V and b in V and (a in seen or b in seen): seen.update((a,b))
  if len(seen)==prev:return seen==V

def histories(n,E):
 m=len(E)
 @lru_cache(None)
 def count(s):
  ok=connected(range(n),[e for e,t in zip(E,s) if t!=1])
  if min(s)==2:return 1,1
  total=good=0
  for i,t in enumerate(s):
   if t<2:
    a,b=count(s[:i]+(t+1,)+s[i+1:])
    total+=a;good+=b
  return total,good if ok else 0
 total,good=count((0,)*m)
 assert total==factorial(2*m)//2**m
 assert (good>0)==all(connected(range(n),E[:i]+E[i+1:]) for i in range(m))
 assert total-good>=factorial(m)**2
 if m<=4:
  success=0
  for seq in permutations(range(2*m)):
   if any(seq.index(2*i)>seq.index(2*i+1) for i in range(m)):continue
   active=set(E)
   for j in seq:
    active.symmetric_difference_update([E[j//2]])
    if not connected(range(n),active):break
   else:success+=1
  assert success==good
 return total,good

def replace(n,E,order,add_first):
 V=set(range(n));F=set(E)
 for v in order:
  new=v+n
  edges={tuple(sorted((new,b if a==v else a))) for a,b in F if v in (a,b)}
  for add in (add_first,not add_first):
   if add:V.add(new);F.update(edges)
   else:V.remove(v);F={e for e in F if v not in e}
   if not connected(V,F):return False
 assert V==set(range(n,2*n)) and F=={(a+n,b+n) for a,b in E}
 return True
with open('models.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('n mask edges histories intact orders add_first remove_first'.split())
 for n in range(2,6):
  c=Counter();pairs=list(combinations(range(n),2))
  for mask in range(1<<len(pairs)):
   E=[e for i,e in enumerate(pairs) if mask>>i&1]
   if not connected(range(n),E):continue
   c['graphs']+=1
   t=g=''
   if n<=4:
    t,g=histories(n,E);c['histories']+=t;c['intact']+=g;c['both']+=g>0
   a,b=[sum(replace(n,E,p,first) for p in permutations(range(n))) for first in (True,False)]
   k=factorial(n)
   assert a==k and b==k*all(connected(set(range(n))-{v},E) for v in range(n))
   c['orders']+=k;c['add']+=a;c['remove']+=b
   w.writerow([n,mask,len(E),t,g,k,a,b])
  print(n,dict(c))
