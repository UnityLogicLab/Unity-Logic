from itertools import product
from collections import Counter
import csv
D=[0,1,2,3,3,2,1,0]
H=Counter()
exact=set()
def visit(path,owners):
 n=len(path)
 if n==8:
  p=tuple(range(8))
  for step in range(1,9):
   q=tuple(path[j] for j in p)
   if any(q[i]==q[j] and D[i]!=D[j] for i in range(8) for j in range(i)):
    H[step]+=1
    return
   if len(set(q))==len(set(p)):break
   p=q
  H[0]+=1
  if all(D[path[i]]==(D[i]+1)%4 for i in range(8)):exact.add(path)
  return
 for j in range(8):
  if j in owners and owners[j]!=D[n]:
   H[1]+=8**(7-n)
  else:visit(path+(j,),owners|{j:D[n]})
visit((),{})
assert sum(H.values())==8**8
assert H==Counter({int(x[1]):int(x[2]) for x in map(str.split,open('log.txt')) if x[0]=='loss'})
rows=list(csv.DictReader(open('continuations.csv')))
assert {tuple(int(r[f's{i}']) for i in range(8)) for r in rows}==exact and len(exact)==len(rows)==256
for r in rows:
 assert int(r['id'])==sum(int(r[f's{i}'])*8**i for i in range(8))
for i in range(8):
 assert all(D[i]!=D[i^(1<<b)] for b in range(3))
print('Verified',H,'exact',len(exact))
