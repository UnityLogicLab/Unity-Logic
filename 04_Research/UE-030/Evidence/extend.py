from itertools import combinations
from collections import Counter
import csv
with open('extended.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['n','steps','connected','traces','unique','max_group'])
 for n in range(4,7):
  E=list(combinations(range(n),2));T=[]
  for m in range(1<<len(E)):
   adj=[[] for _ in range(n)]
   for i,(a,b) in enumerate(E):
    if m>>i&1:adj[a].append(b);adj[b].append(a)
   v=(1,)+(0,)*(n-1);h=[v]
   for t in range(n):
    v=tuple(sum(v[j] for j in a) for a in adj);h.append(v)
   if all(any(c) for c in zip(*h)):T.append(tuple(h[1:]))
  for k in range(1,n+1):
   c=Counter(h[:k] for h in T);r=[n,k,len(T),len(c),sum(q==1 for q in c.values()),max(c.values())]
   print(*r);w.writerow(r)
