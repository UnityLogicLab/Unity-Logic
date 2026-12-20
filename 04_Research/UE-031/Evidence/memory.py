import csv,itertools as it
from collections import Counter
E=list(it.combinations(range(6),2))
cols=[(1<<i)|(1<<j) for i,j in E]+[1<<i for i in range(6)]
def parity(m):
 p=0
 for i in range(15):
  if (m>>i)&1:p^=cols[i]
 return p
def fix(c):
 s=(c>>15)^parity(c)
 return c if not s else c^(1<<cols.index(s))
M=[int(r['mask']) for r in csv.DictReader(open('policy6.csv'))]
C=[m|(parity(m)<<15) for m in M]
assert len(C)==len(set(C))==26704
for c in C:
 for i in range(21):assert fix(c^(1<<i))==c
# A received word can come from the intact original (two flips at same position)
# or a set of distinct words at distance two, never both (minimum distance 3).
counts=bytearray(1<<21)
for c in C:
 for i,j in it.combinations(range(21),2):
  counts[c^(1<<i)^(1<<j)]+=1
assert all(not counts[c] for c in C)
H=Counter(counts);del H[0]
assert sum(k*v for k,v in H.items())==len(C)*210
N=len(C)*441;best=21*len(C)+2*sum(H.values());unique=21*len(C)+2*H[1]
print('memory: total, unambiguous, best_final, active, best_rate',N,unique,best,N,best/N)
print(sorted(H.items()))
with open('ambiguity.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['origins','words','ordered_cases','best_correct'])
 w.writerow([1,len(C)+H[1],unique,unique])
 for k,v in sorted(H.items()):
  if k!=1:w.writerow([k,v,k*v*2,v*2])
a=(1<<15)-1;b=a^1^(1<<1)
x=a|(parity(a)<<15);y=b|(parity(b)<<15)
assert y in C
print('example',a,b,[i for i in range(21) if (x^y)>>i&1])
