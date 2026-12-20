import csv
from itertools import combinations
rows=[]
for n in range(1,5):
 top=(1<<n)-1
 eligible=closed=failed=0
 for bits in range(1<<top):
  family={top}|{s for s in range(top) if (bits>>s)&1}
  if not all((top^(1<<k)) in family for k in range(n)):continue
  eligible+=1
  if all((s&t) in family for s,t in combinations(family,2)):
   closed+=1
   failed+=int(0 not in family)
 assert not failed
 rows.append((n,eligible,closed,failed))
print(rows)
with open('intersection.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['n','single_removal','closed','closed_false_empty']);w.writerows(rows)
