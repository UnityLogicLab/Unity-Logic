"""Sensitivity: total accessibility vs. restricted accessibility; independent P vs. A."""
import csv
from pathlib import Path
from itertools import product
p=Path(__file__).resolve().parent
out=[]
for n in range(1,5):
 guesses=product(range(1<<n),repeat=2);counts=[0,0,0,0]
 for potential,actual in guesses:
  counts[0]+=1;counts[1]+=int((actual|potential)==potential)
  counts[2]+=int(potential==(1<<n)-1 and actual==0)
  counts[3]+=int((actual|potential)!=potential)
 assert counts==[4**n,3**n,1,4**n-3**n]
 out.append([n]+counts)
with (p/'independent.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow('n free_pairs A_subset_P universal_P_empty_A violations'.split());w.writerows(out)
# Four modes: one initial empty mode; the others {a},{b},{a,b}.
# Use accessible alternatives directly. Requirements: reflexivity + transitivity.
out=[]
for edges in product((0,1),repeat=12):
 E={(i,i)for i in range(4)}|{pair for pair,s in zip(((i,j)for i in range(4)for j in range(4)if i!=j),edges)if s}
 if any((i,k)not in E for i,j in E for h,k in E if j==h):continue
 reachable=sorted(j for i,j in E if i==0)
 U=0
 for x in reachable:U|=x
 out.append([' '.join(str(4*i+j)for i,j in sorted(E)),' '.join(map(str,reachable)),U,int(3 in reachable)])
assert len(out)==355 and all((q[2]==3)==(q[3]==1 or q[1]=='0 1 2')for q in out)
print('preorders',len(out),'full P',sum(q[2]==3 for q in out),'joint',sum(q[3]for q in out))
with (p/'accessibility.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow('arcs accessible_from_0 P_at_0 joint_at_0'.split());w.writerows(out)
