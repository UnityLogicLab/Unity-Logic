"""Rebuild using recursion on the link of the last vertex, including partial supports."""
import csv
from pathlib import Path
from itertools import combinations
from collections import Counter
from functools import reduce
from operator import or_
root=Path(__file__).resolve().parent
def read(name):
 with (root/name).open()as f:return list(csv.DictReader(f))
D={frozenset(),frozenset([0])}
records=read('families.csv');graphs=read('graphs.csv')
for n in range(1,6):
 bit=1<<(n-1);X=2*bit-1
 D={a|frozenset(x+bit for x in b) for a in D for b in D if b<=a}
 Y={a for a in D if reduce(or_,a,0)==X}
 rows=[r for r in records if int(r['n'])==n]
 assert len(rows)==len(Y) and Y=={frozenset(map(int,r['members'].split())) for r in rows}
 pairs=[2**i+2**j for i,j in combinations(range(n),2)]
 hist=Counter()
 for r in rows:
  F=set(map(int,r['members'].split()))
  missing=[s.bit_count() for s in set(range(X+1))-F if all(a in F for a in range(1,s) if s&a==a)]
  m=min(missing,default=0)
  g=sum(2**i for i,e in enumerate(pairs) if e in F)
  assert (int(r['graph']),int(r['size']),int(r['first_missing']))==(g,len(F),m if m>=3 else min((k for k in missing if k>=3),default=0))
  hist[g]+=1
 for r in graphs:
  if int(r['n'])!=n:continue
  g=int(r['graph']);E={e for i,e in enumerate(pairs)if g>>i&1}
  assert hist[g]==int(r['fibre'])
  assert int(r['triangle'])==any((x^y)in E for x in E for y in E)
  assert int(r['connected'])==all(any((s&e) not in (0,e) for e in E) for s in range(1,X))
 print(n,len(D),len(Y),'OK')
# For arbitrary covers with empty set included, complements of the missing vertices.
for r in read('control.csv'):
 from math import comb
 n=int(r['n'])
 assert int(r['families'])==sum((-1)**k*comb(n,k)*2**(2**(n-k)-1)for k in range(n+1))
 assert int(r['unique'])==1
print('control OK')
for row in read('summary.csv'):
 n=int(row['n'])
 G=[r for r in graphs if int(r['n'])==n]
 F=[r for r in records if int(r['n'])==n]
 C=[int(g['fibre']) for g in G if int(g['connected'])]
 H=[int(g['fibre']) for g in G]
 gaps=Counter(int(r['first_missing'])for r in F)
 assert list(map(int,row.values()))==[n,len(F),len(H),H.count(1),gaps[3],gaps[4],gaps[5],max(H),len(C),C.count(1),sum(C)]
print('summary OK')
