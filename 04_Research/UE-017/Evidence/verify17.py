from itertools import product,combinations
from pathlib import Path
from collections import Counter
import csv
base=Path(__file__).resolve().parent
rows=[]
for k in [3,4]:
 domain=list(product(range(2),repeat=k))
 for s in range(1,k+1):
  parts=list(combinations(range(k),s))
  masks=[]
  for coords in parts:
   for pattern in product(range(2),repeat=s):
    masks.append(sum(2**i for i,x in enumerate(domain) if tuple(x[j]for j in coords)==pattern))
  g=Counter(tuple((v&m).bit_count()for m in masks) for v in range(2**len(domain)))
  rows.append([k,s,sum(g.values()),len(g),sum(c>1 for c in g.values()),sum(c for c in g.values()if c>1),max(g.values())])
  if s==k-1:
   even=sum(2**i for i,t in enumerate(domain)if sum(t)%2==0)
   odd=(2**len(domain)-1)^even
   assert all((even&m).bit_count()==(odd&m).bit_count()==1 for m in masks)
with open(base/'marginals.csv') as f:
 r=csv.reader(f);next(r);assert rows==[list(map(int,t)) for t in r]
print('All marginal counts verified by complete projection, including parity witnesses.')
