from itertools import combinations,permutations
from pathlib import Path
from collections import Counter
import csv
root=Path(__file__).resolve().parent
def read(name):
 with (root/name).open()as f:return list(csv.DictReader(f))
D=read('time.csv')
counts=Counter()
for r in D:
 n,g,b,m,l,h,u,f=map(int,r.values());V=range(n)
 edges=list(combinations(V,2))
 def edge(i,j):return (g>>edges.index(tuple(sorted((i,j)))))&1
 def extend(p):
  if len(p)==n-1:
   if edge(p[-1],0):yield p+(0,)
   return
  for x in range(2,n):
   if x not in p and edge(x,p[-1]):yield from extend(p+(x,))
 def code(p):
  return (tuple(b>>x&1 for x in p),tuple(edge(p[i],p[j])for i,j in edges))
 paths=list(extend((1,)))
 assert (len(paths),len(set(map(code,paths))))==(l,h)
 assert u==(l==1) and h*m==l
 counts[n,0 if not l else 1 if l==1 else 2 if h==1 else 3]+=1
for row in read('summary.csv'):
 n,t,*a=map(int,row.values())
 assert a==[counts[n,i]for i in range(4)] and t==sum(a)
assert len(D)==1601
print('1601 models verified by path expansion and reindexing.')
n=5;edges=list(combinations(range(n),2));g=1023-16;b=31
paths=list(extend((1,)))
assert len(paths)==4 and len(set(map(code,paths)))==2
print('K5 minus edge (1,2):',paths,'2 classes')
