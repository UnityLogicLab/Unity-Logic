from itertools import product
from collections import Counter
from math import gcd
import csv
def children(a,b):
 return (a,a+b),(a+b,b)
def parent(a,b):
 assert a!=b
 return (a,b-a) if a<b else (a-b,b)
def save(file,header,rows):
 with open(file+'.csv','w',newline='') as f:
  w=csv.writer(f); w.writerow(header);w.writerows(rows)
rows=[]
level={(1,1)};seen=set()
for t in range(17):
 assert len(level)==2**t and seen.isdisjoint(level)
 seen.update(level)
 assert all(gcd(a,b)==1 for a,b in level)
 h=Counter(max(s) for s in level)
 rows.append((t,len(level),len(seen),min(h),max(h),len(h)))
 if t<16:
  new=set()
  for s in level:
   for r in children(*s):
    assert parent(*r)==s and max(r)>max(s)
    new.add(r)
  level=new
save('depth',['t','states','cumulative','min_max','max_max','distinct_max'],rows)
print('depth',rows[::4])
rows=[]; dist=[]
for B in (1,2,3,5,8,10,16,32,64,100):
 stack=[(1,1,0)]; visited=set();leaves=Counter()
 while stack:
  a,b,t=stack.pop();assert (a,b) not in visited;visited.add((a,b))
  if a+b>B:leaves[t]+=1
  else:stack.extend((i,j,t+1) for i,j in children(a,b))
 assert visited=={(a,b) for a in range(1,B+1) for b in range(1,B+1) if gcd(a,b)==1}
 assert len(visited)==2*sum(leaves.values())-1 and max(leaves)==B-1
 rows.append((B,len(visited),sum(leaves.values()),min(leaves),max(leaves)))
 dist.extend((B,k,v) for k,v in sorted(leaves.items()))
save('bounds',['B','states','leaves','shortest','longest'],rows)
save('lengths',['B','steps','leaves'],dist)
print('bounds',rows)
rows=[]
for n in range(1,6):
 H=Counter()
 for f in product(range(n),repeat=n):
  for x in range(n):
   path=[]
   while x not in path:
    path.append(x);x=f[x]
   period=len(path)-path.index(x);H[period]+=1
 assert sum(H.values())==n**(n+1)
 for k in H:
  from math import perm
  assert H[k]==sum(perm(n,d)*n**(n-d) for d in range(k,n+1))
 rows.extend((n,k,H[k]) for k in sorted(H))
 print(n, sorted(H.items()))
save('feedback',['n','period','cases'],rows)
