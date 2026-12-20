from itertools import combinations
from collections import Counter
import csv

def partitions(n,p=(0,)):
 if len(p)==n:
  yield p
 else:
  for a in range(2+max(p)):yield from partitions(n,p+(a,))
def components(n,E):
 adj=[set() for _ in range(n)]
 for a,b in E:adj[a].add(b);adj[b].add(a)
 labels={}
 for v in range(n):
  if v in labels:continue
  labels[v]=v;todo=[v]
  while todo:
   for u in adj[todo.pop()]:
    if u not in labels:labels[u]=v;todo.append(u)
 return tuple(labels[i] for i in range(n))
def quotient(E,p):
 return {tuple(sorted((p[u],p[v]))) for u,v in E if p[u]!=p[v]}
def key(p):return ''.join(map(str,p))
def run(n):
 pairs=list(combinations(range(n),2))
 P=[p for p in partitions(n) if max(p)>0]
 counts=Counter()
 with open(f'graphs{n}.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['mask','parts','views','connected_views','binary_empty','mixed_fewer','faithful','connected_fibres','first_false_unity'])
  for mask in range(1<<len(pairs)):
   E=[e for i,e in enumerate(pairs) if mask>>i&1]
   L=components(n,E);c=len(set(L))
   counts['graphs']+=1;counts['connected']+=c==1
   qconn=empty=mixed=faith=good=0;first=''
   for p in P:
    k=1+max(p);Q=quotient(E,p);d=len(set(components(k,Q)))
    qconn+=d==1;empty+=k==2 and not Q
    mix=any(p[i]==p[j] and L[i]!=L[j] for i,j in pairs)
    assert (d<c)==mix and d<=c
    mixed+=mix;faith+=not mix
    sub=components(n,[(i,j) for i,j in E if p[i]==p[j]])
    connected_fibres=len(set(sub))==k
    good+=connected_fibres
    if connected_fibres:assert d==c
    if c==1:
     assert d==1
     counts['preserved']+=1
     counts['noncomplete']+=len(Q)<k*(k-1)//2
    elif d==1:
     counts['apparent']+=1
     if not first:first=key(p)
   assert empty==2**(c-1)-1 and (empty==0)==(c==1)
   counts['views']+=len(P);counts['cuts']+=2**(n-1)-1;counts['empty']+=empty
   counts['mixed']+=mixed;counts['good']+=good
   w.writerow([mask,c,len(P),qconn,empty,mixed,faith,good,first])
 print(n,dict(counts))
for n in range(2,6):run(n)
