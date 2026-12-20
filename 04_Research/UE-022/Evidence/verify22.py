"""Independent generation via strict subset chains of the Boolean lattice."""
from pathlib import Path
from itertools import permutations
import csv
root=Path(__file__).resolve().parent
def read(f):
 with (root/f).open()as fp:return list(csv.DictReader(fp))
def walk(x):
 if x==7:yield (7,);return
 for y in range(1,8):
  if x!=y and x|y==y:
   for tail in walk(y):yield (x,)+tail
chains=set(walk(0))
def decode(s):return tuple(int(x,2) for x in s.split())
P=[decode(r['states']) for r in read('paths.csv')]
assert len(P)==len(chains)==13 and set(P)==chains
def swap(x,i,j):
 if bool(x&i)!=bool(x&j):return x^(i|j)
 return x
def image(g):
 return [1<<P.index(tuple(g(z)))for z in P]
ops=[image(lambda z:[swap(x,4,2)for x in z]),image(lambda z:[swap(x,2,1)for x in z]),image(lambda z:[7-x for x in z[::-1]])]
rows=read('families.csv')
assert {int(r['mask']) for r in rows}==set(range(1,8192)) and len(rows)==8191
for r in rows:
 mask=int(r['mask']);indices=[i for i in range(13)if mask>>i&1]
 s,t,d=(sum(op[i]for i in indices)==mask for op in ops)
 cuts=[v for i in indices for v in P[i][1:-1]]
 freq=[sum(bool(x&k)for x in cuts)for k in (4,2,1)]
 check=[len(indices),all(x&4 for x in cuts),s and t,d,len(set(freq))==1,(0,7)in [P[i]for i in indices],not cuts,2*freq[0]-freq[1]-freq[2],len(cuts)]
 assert list(map(int,list(r.values())[1:]))==check
for r in read('summary.csv'):
 rules={'both':['symmetric','reverse'],'all':[],'priority_equal':['priority','equal_rank'],'priority_reverse':['priority','reverse'],'priority_symmetric':['priority','symmetric']}
 label=r['condition']
 group=[m for m in rows if all(m[key]=='1'for key in rules.get(label,[label]))]
 assert [len(group),sum(int(m['joint_allowed'])for m in group),sum(int(m['joint_only'])for m in group)]==list(map(int,list(r.values())[1:]))
print('OK: 13 chains, 8191 families, 9 comparisons')
prefix={p[:i]for p in chains for i in range(1,len(p)+1)}
from collections import defaultdict
groups=defaultdict(set)
for z in prefix:groups[tuple(x.bit_count()for x in z)].add(z)
safe=[g for g in groups.values() if all(x==0 or x&4 for p in g for x in p)]
assert len(prefix)==26 and len(groups)==8 and len(safe)==2
partial=read('partial.csv')
assert {tuple(sum(bit for k,bit in zip('BCR',(4,2,1))if 0<int(r[k])<=i) for i in range(1+max(int(r[k])for k in 'BCR')))for r in partial}==prefix
print('OK: 26 prefixes and 8 orbits, 2 compatible')
