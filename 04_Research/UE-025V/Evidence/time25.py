"""UE-025V. Decorate UE-025B models with P and test simple succession."""
from itertools import combinations,permutations
from math import factorial
from pathlib import Path
from collections import Counter
import csv
root=Path(__file__).resolve().parent
rows=[];stats=[]
with (root/'base.csv').open()as f:raw=list(csv.DictReader(f))
for n in range(2,7):
 V=range(n);pairs=list(combinations(V,2));L=[]
 for r in raw:
  if int(r['n'])!=n:continue
  g=int(r['graph']);m=int(r['symmetries'])
  E={frozenset(e) for j,e in enumerate(pairs) if g>>j&1}
  paths=[(1,)+p+(0,)for p in permutations(range(2,n)) if all(frozenset(e) in E for e in zip((1,)+p,p+(0,)))]
  assert len(paths)%m==0
  O=[list(map(int,s))for s in r['orbits'].split()]
  masks=[b for b in range(1<<n)if all((len(o)>1 or b>>o[0]&1)and len({b>>i&1 for i in o})==1 for o in O)]
  for b in masks:L.append([n,g,b,m,len(paths),len(paths)//m,int(len(paths)==1),sum(len(o)==1 for o in O)])
 rows.extend(L)
 stats.append([n,len(L),sum(a[4]==0 for a in L),sum(a[4]==1 for a in L),sum(a[4]>1 and a[5]==1 for a in L),sum(a[5]>1 for a in L)])
print(*stats,sep='\n');print(list(map(sum,zip(*stats)))[1:])
for name,head,data in [('time.csv','n graph P group routes classes unique fixed_points',rows),('summary.csv','n types none unique multiple_equivalent inequivalent',stats)]:
 with (root/name).open('w',newline='')as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(data)
for n,g,b,m,l,h,*_ in rows:
 if h>=2:
  print('example',n,g,b,m,l,h);break
