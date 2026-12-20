"""Finite connected worlds with two individually marked terms of an objection."""
from itertools import combinations,permutations
from pathlib import Path
from collections import Counter
import csv
root=Path(__file__).resolve().parent
def save(name,header,rows):
 with (root/name).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
records=[];summary=[]
for n in range(2,7):
 V=range(n);pairs=list(combinations(V,2));seen=set()
 perms=[(0,1)+p for p in permutations(range(2,n))]
 tables=[[1<<pairs.index(tuple(sorted((p[i],p[j]))))for i,j in pairs]for p in perms]
 L=[]
 for g in range(1,1<<len(pairs),2):
  if g in seen:continue
  E=[i for i in range(len(pairs))if g>>i&1]
  A={0}
  for _ in V:
   for i in E:
    if A.intersection(pairs[i]):A.update(pairs[i])
  if len(A)<n:continue
  images=[sum(t[i]for i in E)for t in tables];seen.update(images)
  G=[p for p,q in zip(perms,images)if g==q]
  O=sorted({tuple(sorted({p[x]for p in G})) for x in V})
  single={o[0]for o in O if len(o)==1}
  m=len(O)-len(single)
  row=[n,g,len(set(images)),len(G),' '.join(''.join(map(str,o))for o in O),len(single),m,2**m, int(len(G)==1)]
  L.append(row);records.append(row)
 summary.append([n,len(seen),len(L),sum(x[-1]for x in L),sum(1-x[-1]for x in L),sum(x[-2]for x in L),sum(x[-2]-1 for x in L)])
print(*summary,sep='\n')
print('totals',list(map(sum,zip(*summary)))[1:])
save('worlds.csv','n graph copies symmetries orbits unique_vertices nonsingleton_orbits admissible_P rigid',records)
save('summary.csv','n labelled types all_unique ambiguous possible_P partial_P',summary)
