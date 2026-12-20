from itertools import product
from math import comb
import csv
def write(file,header,data):
 with open(file+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(data)
def examine(n):
 total=1<<n; allset=total-1
 rows=[[0,0,0,0] for _ in range(n)]
 edges=[(x,x|(1<<i)) for x in range(total) for i in range(n) if not x>>i&1]
 for f in range(1<<allset):
  a=[(f>>j)&1 for j in range(allset)]+[1]
  mono=int(all(a[x]<=a[y] for x,y in edges))
  for k in range(n):
   if any(not a[j] for j in range(total) if n-j.bit_count()<=k):break
   r=rows[k];r[0]+=1;r[1]+=a[0];r[2]+=mono;r[3]+=mono*a[0]
 for k,r in enumerate(rows):
  assert r[0]==2**(total-sum(comb(n,i) for i in range(k+1)))==2*r[1]
  assert r[3]==1
  yield (n,k,*r)
rows=[r for n in range(1,5) for r in examine(n)]
print(*rows,sep='\n')
write('tests','n k compatible true_empty monotone monotone_true_empty',rows)
models=[(1,u,v,w,int(u),int(not u or v),int(not v or w)) for u,v,w in product((0,1),repeat=3)]
write('premises','local source_presence self_now self_bare transfer reflexivity persistence',models)
for j in (4,5,6):
 assert any(not row[3] and not row[j] and sum(row[4:])==2 for row in models)
assert all(row[3] for row in models if all(row[4:]))
write('witness','mask remaining constant any',[(x,x.bit_count(),1,int(x!=0)) for x in range(16)])
