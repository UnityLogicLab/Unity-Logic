"""Enumerate all downward closed possibility families with full support."""
from pathlib import Path
from itertools import combinations, permutations
from collections import Counter
import csv
root=Path(__file__).resolve().parent
def save(name,head,rows):
 with (root/name).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
results=[];records=[];graphs=[]
for n in range(1,6):
 X=(1<<n)-1
 edges=[(1<<i)|(1<<j) for i,j in combinations(range(n),2)]
 high=sorted([a for a in range(1,X+1) if a.bit_count()>=2],key=int.bit_count)
 def visit(i,F):
  if i==len(high):
   yield frozenset(F);return
  a=high[i]
  yield from visit(i+1,F)
  if all((a^(1<<v)) in F for v in range(n) if a>>v&1):
   yield from visit(i+1,F|{a})
 cnt=Counter();count=Counter()
 for F in visit(0,{0}|{1<<v for v in range(n)}):
  g=sum(1<<i for i,e in enumerate(edges) if e in F)
  H=frozenset(a for a in range(X+1) if all(e in F for e in edges if e&a==e))
  assert F<=H
  missing=min((a.bit_count() for a in H-F),default=0)
  cnt[g]+=1;count[missing]+=1
  records.append([n,g,' '.join(map(str,sorted(F))),len(F),missing])
 tri=conn=unique=total_conn=0
 for g,c in sorted(cnt.items()):
  E=[e for i,e in enumerate(edges) if g>>i&1]
  t=any(all(e in E for e in edges if e&a==e)for a in range(1,X+1) if a.bit_count()==3)
  S=1
  for _ in range(n):
   for e in E:
    if e&S:S|=e
  assert (c==1)==(not t)
  tri+=t;conn+=S==X;unique+=(S==X and c==1);total_conn+=c*(S==X)
  graphs.append([n,g,c,int(t),int(S==X)])
 assert count[0]==len(cnt)==2**len(edges)
 results.append([n,sum(cnt.values()),len(cnt),len(cnt)-tri,count[3],count[4],count[5],max(cnt.values()),conn,unique,total_conn])
print(*results,sep='\n')
save('summary.csv','n families graphs unique missing3 missing4 missing5 max_fibre connected connected_unique connected_families',results)
save('families.csv','n graph members size first_missing',records)
save('graphs.csv','n graph fibre triangle connected',graphs)
# Control without downward closure. Empty state always included.
def controls(n):
 V=range(1<<n); X=(1<<n)-1
 pairs=[a for a in V if a.bit_count()==2]
 cnt=Counter()
 for mask in range(1,1<<(X)):
  F=[a for a in V if a and mask>>(a-1)&1]
  if not all(any(a>>v&1 for a in F) for v in range(n)):continue
  g=sum(1<<i for i,e in enumerate(pairs)if any(a&e==e for a in F))
  cnt[g]+=1
 return [n,sum(cnt.values()),len(cnt),sum(v==1 for v in cnt.values()),max(cnt.values())]
control=list(map(controls,range(1,5)))
save('control.csv','n families graphs unique max_fibre',control)
print('control',control)
