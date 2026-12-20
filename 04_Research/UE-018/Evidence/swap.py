from pathlib import Path
import csv
from itertools import combinations
out=Path(__file__).resolve().parent
total=0
for n in range(3,7):
 edges=list(combinations(range(n),2));ne=len(edges)
 changed=[0]*(1<<ne)
 for i,(x,y) in enumerate(edges):
  p=list(range(n));p[x],p[y]=p[y],p[x]
  lut=[edges.index(tuple(sorted((p[a],p[b]))))for a,b in edges]
  for m in range(1<<ne):
   moved=sum(((m>>j)&1)<<q for j,q in enumerate(lut))
   if moved!=m:changed[m]|=1<<i
   receiver=any(((m>>edges.index(tuple(sorted((x,z)))))&1)!=((m>>edges.index(tuple(sorted((y,z)))))&1)for z in range(n)if z not in (x,y))
   assert receiver==(moved!=m)
   total+=1
 if n<=4:
  for k in (1,2,3):
   for r in csv.DictReader(open(out/f'modes_{n}_{k}.csv')):
    c=0
    for m in r['modes'].split():c|=changed[int(m)]
    assert c==int(r['distinguished'])
print(total,'single-graph pair tests, plus all recorded families. OK')
