"""UE-018. Exact finite enumeration. Python >=3.10, no external packages."""
from pathlib import Path
from itertools import combinations, permutations, product
from functools import reduce
from operator import or_
from collections import Counter
import csv
out=Path(__file__).resolve().parent
def save(name,fields,rows):
 with (out/name).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def universe(n):
 V=range(n); E=list(combinations(V,2));g=range(1<<len(E))
 def adj(m):
  z=[set()for i in V]
  for k,(i,j) in enumerate(E):
   if m>>k&1:z[i].add(j);z[j].add(i)
  return z
 A=[adj(m)for m in g]
 def conn(a):
  if not n:return False
  x={0}
  for _ in V:x|=set().union(*(a[i]for i in x))
  return len(x)==n
 C=list(map(conn,A))
 S=[sum(1<<k for k,(i,j)in enumerate(E)if (a[i]^a[j])-{i,j})for a in A]
 return V,E,g,A,C,S
def sym(n):
 V,E,g,A,C,S=universe(n)
 def perm(p):
  return [1<<E.index(tuple(sorted((p[i],p[j]))))for i,j in E]
 perms=[(p,perm(p))for p in permutations(V)]
 seen=set();trans=full=unl=unlt=0
 for m in g:
  if m in seen:continue
  orbit=set();images=set()
  bits=[k for k in range(len(E))if m>>k&1]
  for p,l in perms:
   t=sum(l[k]for k in bits);orbit.add(t)
   if t==m and n:images.add(p[0])
  seen.update(orbit);unl+=1
  if n and len(images)==n:
   trans+=len(orbit);unlt+=1
   if m:full+=len(orbit)
 assert len(seen)==len(g)
 if n>=3:assert [i for i in g if not S[i]]==[0,len(g)-1]
 return [n,len(g),unl,trans,unlt,full,sum(C),sum(bool(x)for x in S),sum(n>1 and x==len(g)-1 for x in S)]
def families(n,k):
 V,E,g,A,C,S=universe(n);F=len(g)-1
 c=Counter(); rows=[]
 for modes in combinations(g,k):
  union=reduce(or_,modes);mask=reduce(or_,(S[m]for m in modes))
  flips=reduce(or_,(x^y for x,y in combinations(modes,2)if (x^y).bit_count()==1),0)
  cover=all((A[flips][i]|A[flips][j])-{i,j} for i,j in E)
  complete=mask==F
  if cover:assert complete
  if C[flips]:assert cover
  assert bool(mask)==any(0<m<F for m in modes)
  for a,v in enumerate([True,C[union],bool(mask),complete,C[flips],cover,complete and not cover,complete and all(S[m]!=F for m in modes),C[union]and not complete]):
   c[a]+=int(v)
  rows.append([' '.join(map(str,modes)),union,flips,mask,int(complete),int(cover)])
 save(f'modes_{n}_{k}.csv','modes union single_flips distinguished all cover',rows)
 return [n,k]+[c[j]for j in range(9)]
def response(n):
 # Two binary inputs, one binary output, two initial memory states if n=2.
 cnt=Counter()
 for rule in product(range(n),repeat=n*2):
  # memory only, next state indexed by (initial, input)
  for dec in product((0,1),repeat=n):
   rec=rule[0]!=rule[1]
   read=dec[rule[0]]!=dec[rule[1]]
   cnt[rec,read]+=1
   assert rec or not read
 return [[n,int(rec),int(read),cnt[rec,read]]for rec,read in product((False,True),repeat=2)]
if __name__=='__main__':
 a=[sym(i)for i in range(7)]
 save('graphs.csv','n labelled classes transitive transitive_classes transitive_with_edge connected any_pair all_pairs',a)
 b=[families(n,k)for n in (3,4)for k in (1,2,3)]
 save('families.csv','n k total union_connected any_pair all_pairs flips_connected cover all_without_cover complementary union_connected_not_all',b)
 c=sum([response(i)for i in (1,2,3)],[])
 save('memory.csv','states distinct_memory distinct_output count',c)
 print(a,b,c,sep='\n')
