from itertools import combinations
from collections import defaultdict,Counter
from functools import lru_cache
import csv
def run(n):
 E=list(combinations(range(n),2))
 graphs=[]; R={}; classes={}
 for m in range(1<<len(E)):
  adj=[[] for i in range(n)]
  for k,(a,b) in enumerate(E):
   if (m>>k)&1:adj[a].append(b);adj[b].append(a)
  if any(not a for a in adj):continue
  seen={0}
  for i in range(n):seen.update(j for v in list(seen) for j in adj[v])
  if len(seen)<n:continue
  graphs.append(m);row=[]
  for i in range(n):
   v=tuple(int(i==j) for j in range(n));z=[]
   for t in range(n):
    v=tuple(sum(v[j] for j in a) for a in adj);z.extend(v)
   key=tuple(z);row.append(classes.setdefault(key,len(classes)))
  R[m]=row
 def split(S,i):
  D=defaultdict(list)
  for m in S:D[R[m][i]].append(m)
  return [tuple(g) for g in D.values()]
 @lru_cache(None)
 def plan(S):
  if len(S)==1:return 0,0,-1
  choices=[]
  for i in range(n):
   groups=split(S,i)
   if len(groups)<2:continue
   ch=[plan(g) for g in groups]
   choices.append((len(S)+sum(c[0] for c in ch),1+max(c[1] for c in ch),i))
  return min(choices)
 H=Counter();cost=0;paths={};w=[]
 def walk(S,seq):
  if len(S)==1:
   H[len(seq)]+=1;paths[S[0]]=seq;return
  i=plan(S)[2]
  for g in split(S,i):walk(g,seq+(i,))
 first=split(graphs,0)
 for g in first:
  cost+=len(g)+plan(g)[0];walk(g,(0,))
  for m in g:w.append([m,len(g),''.join('ABCDEF'[i] for i in paths[m]),len(paths[m]),*R[m]])
 assert sum(H.values())==len(graphs) and sum(k*v for k,v in H.items())==cost
 print(n,len(graphs),'adaptive',sorted(H.items()),cost,cost/len(graphs))
 with open(f'policy{n}.csv','w',newline='') as f:
  a=csv.writer(f);a.writerow(['mask','first_group','path','steps',*list('ABCDEF'[:n])]);a.writerows(w)
 for k in range(1,n):
  hist=Counter(tuple(R[m][:k]) for m in graphs)
  print('fixed',k,sum(x==1 for x in hist.values()),max(hist.values()))
for n in range(4,7):run(n)
