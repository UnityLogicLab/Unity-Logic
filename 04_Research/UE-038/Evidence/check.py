import csv
from itertools import product
from collections import Counter
def reach(r,i):
 s={i}
 while True:
  u=s.union(*(r[j] for j in s))
  if u==s:return s
  s=u
def test(n):
 V=range(n); E=[(i,j) for i in V for j in V if i!=j];counts=Counter()
 for g in range(1<<len(E)):
  r=[set() for i in V]
  for h,(i,j) in enumerate(E):
   if g>>h&1:r[i].add(j)
  if len(reach(r,0))!=n:continue
  for a in range(1,1<<n):
   A={i for i in V if a>>i&1}
   closed=all(not (r[i]&A) or i in A for i in V)
   back=set(A)
   for _ in V:back|={i for i in V if r[i]&back}
   assert back=={i for i in V if reach(r,i)&A}
   assert (back==A)==closed and 0 in back
   counts[(0 in A,closed)]+=1
 return [n,sum(counts.values()),counts[False,False],counts[True,False],counts[True,True],counts[False,True]]
with open('modes.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['n','total','absent_open','present_open','present_closed','absent_closed'])
 for n in range(1,5):
  row=test(n);w.writerow(row);print(row)
with open('aspects.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['being','self_presence','wholeness','weak','triad'])
 for b,a,h in product(range(2),repeat=3):
  w.writerow([b,a,h,int(b>=max(a,h)),int(b==a==h)])
