"""UE-024. Assess admissible configurations and crossed transitions."""
from pathlib import Path
from itertools import combinations
from collections import Counter
import csv
root=Path(__file__).resolve().parent
def save(name,columns,rows):
 with (root/name).open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(columns.split());w.writerows(rows)
def solve(n):
 X=(1<<n)-1
 cuts=list(range(1,1<<(n-1)))
 allcuts=(1<<len(cuts))-1
 pairs=list(combinations(range(X+1),2))
 cells=list(combinations([1<<i for i in range(n)],2))
 cross={(x,y):[(1<<((x&s)|(y&(X^s))))|(1<<((y&s)|(x&(X^s))))for s in cuts]for x,y in pairs}
 data=[];counts=Counter();kcounts=Counter()
 for F in range(1,1<<(X+1)):
  S=[i for i in range(X+1)if F>>i&1]
  if not all(len({i>>j&1 for i in S})==2 for j in range(n)):continue
  proj=[a|b for a,b in cells if len({x&(a|b)for x in S})!=4]
  seen=1
  for _ in range(n):
   for e in proj:
    if e&seen:seen|=e
  masks=set();union=0;single=0
  for x,y in combinations(S,2):
   m=sum(1<<j for j,b in enumerate(cross[x,y]) if F&b!=b)
   masks.add(m);union|=m
   if m==allcuts:single+=1
   if (x^y).bit_count()==1:assert m==0
  integrated=union==allcuts
  if seen==X:assert integrated
  k=0
  if integrated:
   frontier={0}
   while allcuts not in frontier:
    k+=1
    frontier={a|b for a in frontier for b in masks}
   kcounts[k]+=1
  counts['total']+=1;counts['int']+=integrated; counts['conn']+=seen==X
  counts['invisible']+=integrated and not proj
  counts['one']+=bool(single)
  data.append([n,F,len(S),len(proj),int(seen==X),union,int(integrated),single,k])
 print(n,counts,kcounts)
 return data,[n,counts['total'],counts['int'],counts['conn'],counts['invisible'],counts['one'],counts['int']-counts['one'],max(kcounts)]
rows=[];out=[]
for n in range(2,5):
 d,t=solve(n);rows.extend(d);out.append(t)
save('models.csv','n family states dependent_pairs connected_pairs cut_mask integrated one_transition_count minimum_pairs',rows)
save('summary.csv','n total integrated connected_pairs invisible one multiple max_minimum',out)
