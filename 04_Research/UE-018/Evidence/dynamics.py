"""Autonomous transition, all initial conditions. Receiver state overwritten on every tick."""
from itertools import product,combinations
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
V=range(4);pairs=list(combinations(V,2))
# In mode 0 missing opposite pairs 13,24, in mode 1 missing 12,34 (one-based).
nets=[((1,3),(0,2),(1,3),(0,2)),((2,3),(2,3),(0,1),(0,1))]
def step(mode,pulse,gate):
 nxt=[]
 for a,b in nets[mode]:
  x,y=pulse[a],pulse[b]
  nxt.append({'OR':x|y,'XOR':x^y,'ZERO':0}[gate])
 return 1-mode,tuple(nxt)
def bits(v):return ''.join(str(i)for i in v)
unit=[tuple(int(i==j)for j in V)for i in V]
all_inputs=list(product([0,1],repeat=4))
rows=[]
for m,u in product([0,1],all_inputs):
 or1=step(m,u,'OR');xor1=step(m,u,'XOR')
 rows.append([m+1,bits(u),or1[0]+1,bits(or1[1]),bits(xor1[1]),int(or1!=xor1)])
 if sum(u)<=1:assert or1==xor1
for g in ('OR','XOR','ZERO'):
 hits=[]
 for m in (0,1):
  seen=set()
  for i,j in pairs:
   for z in set(V)-{i,j}:
    if step(m,unit[i],g)[1][z]!=step(m,unit[j],g)[1][z]:seen.add((i,j))
  hits.append(seen)
 for m in (0,1):
  for z,i in product(V,repeat=2):
   assert any(step(m,u,g)[1][z]!=step(m,u[:i]+(1-u[i],)+u[i+1:],g)[1][z] for u in all_inputs)==(i in nets[m][z] and g!='ZERO')
 print(g,len(hits[0]),len(hits[1]),len(hits[0]|hits[1]))
 assert len(hits[0]|hits[1])==(0 if g=='ZERO' else 6)
with open(root/'dynamics.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow('mode input next_mode OR XOR differ'.split());w.writerows(rows)
print('different',sum(q[-1]for q in rows),'of',len(rows))
# same full starting clock phase (mode 1) and source pulse that is held constant over two ticks
# This variant uses an additional fixed source register, unlike the recurrent network.
for i,j in pairs:
 assert any(tuple(step(m,unit[i],'OR')[1][z]for m in (0,1))!=tuple(step(m,unit[j],'OR')[1][z]for m in (0,1))for z in set(V)-{i,j})
print('held source: all six pairs')
