"""Checks via projections, two-colour cuts and complement pairs."""
from pathlib import Path
import csv
from collections import Counter
from itertools import combinations
root=Path(__file__).resolve().parent
with (root/'models.csv').open()as f:records=list(csv.DictReader(f))
for n in range(2,5):
 X=2**n-1;V=set(range(X+1));N=[1<<j for j in range(n)]
 cuts=range(1,(X+1)//2)
 allowed=V-{0}; families=set();hist=Counter()
 for row in records:
  if int(row['n'])!=n:continue
  code=int(row['family']);families.add(code)
  S={x for x in V if code>>x&1}
  assert all({s&b for s in S}=={0,b} for b in N)
  projections={a:{s&a for s in S}for a in V}
  edges={a+b for a,b in combinations(N,2) if len(projections[a+b])<4}
  conn=all(any(e&c and e&(X^c) for e in edges) for c in cuts)
  assert (len(edges),int(conn))==(int(row['dependent_pairs']),int(row['connected_pairs']))
  mask=sum(1<<(c-1)for c in cuts if len(projections[c])*len(projections[X^c])>len(S))
  assert mask==int(row['cut_mask'])
  whole=mask==(1<<len(cuts))-1
  complements=sum(1 for x in S if X-x in S)//2
  assert int(row['one_transition_count'])==int(complements==1)
  k=0
  if whole:
   if complements==1:k=1
   elif n==3:k=2
   else:
    # For each cut index the state pairs whose reshuffled results both remain in S.
    failures=set()
    for x,y in combinations(S,2):
     fails=sum(1<<(a-1) for a in cuts if (x^((x^y)&a)) in S and (y^((x^y)&a)) in S)
     failures.add(fails)
    if any(not a&b for a,b in combinations(failures,2)):k=2
    else:
     assert any(not a&b&c for a,b,c in combinations(failures,3))
     k=3
  assert k==int(row['minimum_pairs']) and int(whole)==int(row['integrated'])
  hist[k]+=1
 from math import comb
 assert len(families)==sum((-2)**i*comb(n,i)*(2**(2**(n-i))-1)for i in range(n+1))
 assert hist[1]==(2**(n-1))*3**(2**(n-1)-1)
 print(n,len(families),sorted(hist.items()))
print('OK')
