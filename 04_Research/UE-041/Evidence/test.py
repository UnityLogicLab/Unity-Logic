import csv
from itertools import product
from collections import Counter
from math import comb
def partitions(n):
 if n==1:yield (0,);return
 for t in partitions(n-1):
  for a in range(max(t)+2): yield t+(a,)
def split(t):
 return [{i for i,s in enumerate(t) if s==j} for j in range(1+max(t))]
rows=[]
for n in range(1,7):
 U=set(range(n))
 for t in partitions(n):
  blocks=split(t)
  p=q=b=0
  for mask in range(1<<n):
   A={i for i in U if mask>>i&1}
   poss=set().union(*(C for C in blocks if C&A))
   sure={i for C in blocks if C<=A for i in C}
   invariant=all(not(C&A) or C<=A for C in blocks)
   assert sure<=A<=poss
   assert (A==poss)==(A==sure)==invariant
   assert invariant==(A==poss==sure)
   p+=invariant;q+=int(poss==U);b+=int(poss==U and A==U)
  assert p==2**len(blocks)
  rows.append([n,''.join(map(str,t)),len(blocks),1<<n,p,q,b])
with open('blocks.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('n classes k all invariant possible_everywhere true_everywhere'.split());w.writerows(rows)
print('partitions',len(rows),'checks',sum(r[3] for r in rows),'invariant',sum(r[4] for r in rows))
with open('presence.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('n local source invariant bridge'.split())
 for n in range(1,5):
  h=Counter()
  for L in product((0,1),repeat=n):
   if not any(L):continue
   for A in product((0,1),repeat=n):
    inv=min(A)==max(A);bridge=all(l<=a for l,a in zip(L,A))
    if inv and bridge:assert all(A)
    h[inv,bridge]+=1
    w.writerow([n,''.join(map(str,L)),''.join(map(str,A)),int(inv),int(bridge)])
  print(n,sum(h.values()),h[True,False],h[True,True],h[False,True])
  assert h[True,True]==h[True,False]==2**n-1
