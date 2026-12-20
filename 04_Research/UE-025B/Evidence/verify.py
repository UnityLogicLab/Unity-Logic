"""Cross-check using marked adjacency matrices and explicit invariant subsets."""
from itertools import permutations,combinations
from pathlib import Path
from math import factorial
import csv
root=Path(__file__).resolve().parent
def read(name):
 with (root/name).open()as f:return list(csv.DictReader(f))
rows=read('worlds.csv')
for sr in read('summary.csv'):
 n=int(sr['n']);V=range(n);pairs=list(combinations(V,2))
 perms=[(0,1)+p for p in permutations(range(2,n))]
 L=[r for r in rows if int(r['n'])==n]
 covered=set();counts=[]
 for r in L:
  g=int(r['graph'])
  def code(p):
   return tuple((g>>pairs.index(tuple(sorted((p[i],p[j])))))&1 for i,j in pairs)
  words=[code(p) for p in perms]
  assert words[0][0] and covered.isdisjoint(words)
  covered.update(words)
  assert len(set(words))==int(r['copies']) and words.count(words[0])==int(r['symmetries'])
  descriptions=[{w for w,p in zip(words,perms)if p[2]==i} for i in range(2,n)]
  groups=[(0,),(1,)]+sorted({tuple(i+2 for i,z in enumerate(descriptions) if z==v) for v in descriptions})
  assert ' '.join(''.join(map(str,o))for o in groups)==r['orbits']
  required={o[0]for o in groups if len(o)==1}
  assert len(required)==int(r['unique_vertices'])
  cnt=0
  for b in range(1<<n):
   S={i for i in V if b>>i&1}
   if required<=S and all(not S.intersection(t) or S.issuperset(t) for t in groups):cnt+=1
  assert cnt==int(r['admissible_P'])
  counts.append(cnt)
 def connected(bits):
  return all(any(e and (s>>i&1)!=(s>>j&1)for e,(i,j)in zip(bits,pairs))for s in range(1,1<<(n-1)))
 all_words={tuple((g>>i)&1 for i in range(len(pairs)))for g in range(1,2**len(pairs),2)}
 assert covered=={w for w in all_words if connected(w)}
 assert list(map(int,sr.values()))==[n,len(covered),len(L),counts.count(1),len(L)-counts.count(1),sum(counts),sum(counts)-len(L)]
 print(n,len(L),len(covered),'OK')
