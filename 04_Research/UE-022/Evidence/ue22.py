"""UE-022. Python 3.10+. No packages required."""
from itertools import product, permutations
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def save(file,headers,rows):
 with (root/file).open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(headers.split());w.writerows(rows)
axes=range(3)
paths=[p for p in product(range(1,4),repeat=3) if set(p)==set(range(1,max(p)+1))]
def name(p):return '>'.join(''.join('BCR'[i] for i in axes if p[i]==j) for j in range(1,max(p)+1))
def dual(p):return tuple(max(p)+1-x for x in p)
def states(p):return [''.join(str(int(t<=s)) for t in p) for s in range(max(p)+1)]
save('paths.csv','id path B C R states reverse priority',[(i,name(p),*p,' '.join(states(p)),name(dual(p)),int(p[0]==1)) for i,p in enumerate(paths)])
rows=[]
for mask in range(1,1<<len(paths)):
 F={p for i,p in enumerate(paths) if mask>>i&1}
 eq=len(set(map(sum,zip(*F))))==1
 priority=all(p[0]==1 for p in F)
 sym=all(q in F for p in F for q in permutations(p))
 rev=all(dual(p) in F for p in F)
 joint=(1,1,1) in F
 force=F=={(1,1,1)}
 gap=sum(c+r-2*b for b,c,r in F)
 mixed=sum(max(p)-1 for p in F)
 if priority:
  assert mixed<=gap<=2*mixed
  assert eq==force
 assert not sym or eq
 rows.append([mask,len(F),*map(int,(priority,sym,rev,eq,joint,force)),gap,mixed])
save('families.csv','mask size priority symmetric reverse equal_rank joint_allowed joint_only gap mixed',rows)
tests=[('all',()),('symmetric',(3,)),('reverse',(4,)),('both',(3,4)),('equal_rank',(5,)),('priority',(2,)),('priority_symmetric',(2,3)),('priority_reverse',(2,4)),('priority_equal',(2,5))]
counts=[]
for label,idx in tests:
 X=[r for r in rows if all(r[i] for i in idx)]
 counts.append([label,len(X),sum(r[6] for r in X),sum(r[7]for r in X)])
print(*counts,sep='\n')
save('summary.csv','condition families joint_allowed joint_only',counts)
print('paths',len(paths),'priority',sum(p[0]==1 for p in paths))
# A zero rank here means that the aspect remains merely possible.
partial=[p for p in product(range(4),repeat=3) if set(p)-{0}==set(range(1,max(p)+1))]
orbits={tuple(sorted(p))for p in partial}
save('partial.csv','B C R orbit priority',[[*p,''.join(map(str,sorted(p))),int(p[0]==1 or max(p)==0)] for p in partial])
ok=[o for o in orbits if all(p[0]==1 or max(p)==0 for p in permutations(o))]
print('partial',len(partial),'orbits',len(orbits),'symmetric',2**len(orbits)-1,'admissible orbits',sorted(ok),'both',2**len(ok)-1)
assert len(partial)==26 and len(orbits)==8 and set(ok)=={(0,0,0),(1,1,1)}
