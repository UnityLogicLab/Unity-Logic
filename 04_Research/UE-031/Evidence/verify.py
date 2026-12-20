import csv,itertools as it
from collections import Counter,defaultdict
for n in (4,5,6):
 names='ABCDEF'[:n]
 rows=list(csv.DictReader(open(f'policy{n}.csv')))
 groups=defaultdict(list);choices=defaultdict(set);leaves=set()
 for r in rows:
  groups[r['A']].append(r);prefix=()
  for x in r['path']:
   choices[prefix].add(x)
   prefix+=((x,r[x]),)
  assert prefix not in leaves;leaves.add(prefix)
 assert all(len(x)==1 for x in choices.values()) and not leaves.intersection(choices)
 def unique(g,cols):
  return sum(v==1 for v in Counter(tuple(r[c] for c in cols) for r in g).values())
 for k in range(1,min(3,n)+1):
  assert len({unique(rows,c) for c in it.combinations(names,k)})==1
 step1=unique(rows,'A')
 step2=sum(max(unique(g,c) for c in names[1:]) for g in groups.values())
 cost=sum(len(r['path']) for r in rows)
 bound=len(rows)*3-step1-step2
 assert bound==cost
 print(n,'identified by 1 and by 2, cost, fixed with early stopping',step1,step2,cost,3*len(rows)-step1-unique(rows,'AB'))
