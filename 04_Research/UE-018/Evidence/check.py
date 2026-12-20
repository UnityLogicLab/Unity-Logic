"""Second implementation: direct receiver tests, permutation and counting checks."""
from itertools import combinations,permutations,product
import csv,math
from pathlib import Path
out=Path(__file__).resolve().parent
def read(name):
 with (out/name).open() as f:return list(csv.DictReader(f))
for row in read('graphs.csv'):
 n=int(row['n']);V=range(n);E=list(combinations(V,2))
 # Burnside check by counting edge orbits of each permutation.
 tot=0
 for p in permutations(V):
  left=set(E); k=0
  while left:
   i,j=next(iter(left));k+=1
   while (i,j) in left:
    left.remove((i,j));i,j=sorted((p[i],p[j]))
  tot+=2**k
 assert tot==int(row['classes'])*math.factorial(n)
 # Cross-check transitivity by testing automorphisms of regular graphs only.
 trans=0;some=0;every=0
 for mask in range(1<<len(E)):
  G={e for k,e in enumerate(E)if (mask>>k)&1}
  def linked(i,j):return tuple(sorted([i,j]))in G
  hits=[any(linked(i,z)!=linked(j,z) for z in V if z not in (i,j))for i,j in E]
  some+=any(hits);every+=bool(hits) and all(hits)
  if n and len({sum(i in e for e in G)for i in V})==1:
   img={p[0]for p in permutations(V)if all(linked(p[i],p[j])for i,j in G)}
   trans+=len(img)==n
 assert [trans,some,every]==[int(row[x])for x in ('transitive','any_pair','all_pairs')]
for row in read('families.csv'):
 n,k=int(row['n']),int(row['k']);V=range(n);E=list(combinations(V,2))
 sets=[{e for z,e in enumerate(E) if mask>>z&1} for mask in range(1<<len(E))]
 records=read(f'modes_{n}_{k}.csv')
 assert len(records)==math.comb(len(sets),k)
 for rec,combo in zip(records,combinations(range(len(sets)),k)):
  assert tuple(map(int,rec['modes'].split()))==combo
  fam=[sets[t]for t in combo]
  switches={e for a,b in combinations(fam,2)if len(a^b)==1 for e in a^b}
  def see(x,z,g):return int(tuple(sorted((x,z))) in g)
  def hit(i,j):return any(see(i,z,g)!=see(j,z,g)for z in V if z!=i and z!=j for g in fam)
  degree=[sum(i in e for e in switches)for i in V]
  cover=degree.count(0)<2 and not any(degree[i]==degree[j]==1 for i,j in switches)
  assert cover==int(rec['cover'])
  assert sum(2**i for i,e in enumerate(E)if hit(*e))==int(rec['distinguished'])
 assert sum(int(r['all'])for r in records)==int(row['all_pairs'])
for r in read('memory.csv'):
 n=int(r['states']);x,y=int(r['distinct_memory']),int(r['distinct_output'])
 expected=n**(2*n-2)*(n*(2**n) if not x and not y else 0 if not x else n*(n-1)*2**(n-1))
 assert expected==int(r['count'])
V=range(4);E=list(combinations(V,2))
rings=[set(E)-{(0,2),(1,3)},set(E)-{(0,1),(2,3)}]
def edge(a,b,g):return tuple(sorted([a,b])) in g
aut=[p for p in permutations(V)if all(edge(p[a],p[b],g)for g in rings for a,b in g)]
assert len({p[0]for p in aut})==4
w=[]
for a,b in E:
 choices=[(k+1,z+1,int(edge(a,z,g)),int(edge(b,z,g)))for k,g in enumerate(rings)for z in V if z not in (a,b) and edge(a,z,g)!=edge(b,z,g)]
 assert choices
 w.append([a+1,b+1,*choices[0]])
with (out/'rings.csv').open('w',newline='')as f:
 o=csv.writer(f);o.writerow('x y mode receiver input_x input_y'.split());o.writerows(w)
print('OK: orbits, graph symmetry, receiver tests, mode witnesses, memory formula')
print('Joint symmetries (numbering 1..4):', [tuple(i+1 for i in p) for p in aut])
print(w)
