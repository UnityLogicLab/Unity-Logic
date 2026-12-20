"""Independent check by permutations of binary codes and separating ordered pairs."""
from itertools import permutations,combinations,product
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def read(s):
 with (root/s).open() as f:return list(csv.DictReader(f))
# Directed cover diagram, numbered 0 to 4. No B,C,R names used.
covers=[(0,1),(1,2),(1,3),(2,4),(3,4)]
order={(i,i)for i in range(6)}|set(covers)|{(4,5)}
for _ in range(6):
 order|={(a,d)for a,b in order for c,d in order if b==c}
W=tuple(range(5))
L=[p for p in permutations(range(8),5) if all(p[i]&p[j]==p[i] for i,j in covers)]
assert len(L)==6
def cols(code):
 return tuple(sorted(''.join(str(x>>i&1)for x in code)for i in range(3)))
assert len({cols(l)for l in L})==1
allcodes={cols(l) for l in permutations(range(8),5)}
triples=read('triples.csv')
assert len(triples)==4960 and len(allcodes)==1120
assert {tuple(t['predicates'].split())for t in triples if t['injective']=='1'}==allcodes
def calc(V,q):
 T=[p for p in product('012'[:q],repeat=len(V)) if all(p[i]<=p[j] for i,x in enumerate(V) for j,y in enumerate(V)if (x,y)in order)]
 need={(i,j)for i,x in enumerate(V)for j,y in enumerate(V) if (x,y)not in order}
 breaks={''.join(p):{(i,j)for i,j in need if p[i]>p[j]}for p in T}
 for k in range(len(T)+1):
  solutions={A for A in combinations(breaks,k)if set().union(*(breaks[a] for a in A))==need}
  if solutions:return k,solutions
core=next(iter(calc(W,2)[1]))
assert core==('00011','00101','01111') and core==cols(L[0])
assert {tuple(t['predicates'].split()) for t in triples if t['exact']=='1'}=={core}
good=read('exact.csv')
assert len(good)==16 and all(set(core)<=set(t['tests'].split()) for t in good)
names=['000','100','110','101','111']
for row in read('subsets.csv'):
 v=[names.index(n)for n in row['profiles'].split()]
 k,s=calc(v,2)
 assert (k,len(s))==(int(row['minimum']),int(row['solutions']))
G={tuple(t.values())for t in read('graded.csv')}
assert calc(W,3)==(2,G) and len(G)==11
for pair in G:
 thresholds={''.join(str(int(d>=a))for d in p) for p in pair for a in '12'}
 assert set(core)<=thresholds
assert calc(tuple(range(6)),2)==(4,{('000001','000111','001011','011111')})
print('OK: 6720 injective ordered codes, 6 monotone, 1 unordered basis.')
print('OK: 31 subsets, 16 exact families, 11 graded pairs with all three thresholds, 6-profile extension.')
