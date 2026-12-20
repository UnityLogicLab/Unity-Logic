import itertools,csv
from pathlib import Path
from collections import Counter
N=6
arch={'local':[{i} for i in range(N)],'pair':[{i//2*2,i//2*2+1} for i in range(N)],'ring':[{i,(i+1)%N} for i in range(N)],'universal':[set(range(N)) for i in range(N)]}
rows=[]
for name,a in arch.items():
 cuts=[([j for j in range(N) if mask>>j&1],sum(bool(s & {j for j in range(N) if mask>>j&1}) for s in a)) for mask in range(1,1<<N)]
 counts=Counter(); margins=Counter()
 for d in itertools.product(range(4),repeat=N):
  mu=min(r-sum(d[j] for j in s) for s,r in cuts)
  ok=mu>=0
  rows.append([name,*d,sum(d),mu,int(ok)])
  if ok: counts[sum(d)]+=1; margins[mu]+=1
 print(name, sum(counts.values()), sorted(counts.items()),sorted(margins.items()))
with open(Path(__file__).with_name('results.csv'),'w') as f:
 w=csv.writer(f);w.writerow(['architecture',*[f'd{i+1}' for i in range(N)],'total','margin','feasible']);w.writerows(rows)
