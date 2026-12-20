"""Second calculation. Directly tests permutations, no imports from ue19."""
from itertools import permutations,combinations
import math,csv
from pathlib import Path
D=Path(__file__).resolve().parent
def read(path):
 with open(D/path)as f:return list(csv.DictReader(f))
def count(n):
 p=range(n);univ=set(p);masks=range(2**n)
 s=[{i for i in p if m&(1<<i)}for m in masks]
 stats={};all_counts=[0]*8
 e=list(combinations(p,2))
 for r in read('invariant.csv'):
  if int(r['n'])!=n:continue
  m=int(r['graph']);edges={ab for j,ab in enumerate(e) if m&(1<<j)}
  aut=[a for a in permutations(p) if {tuple(sorted((a[i],a[j]))) for i,j in edges}==edges]
  tests=[]
  for a in aut:
   for j,t in enumerate(s):
    q=sum(2**a[i]for i in t)
    if q!=j:tests.append((1<<q)|(1<<j))
  stats[m]=(set(tests),[0]*8,list(map(int,list(r.values())[2:])))
 uniform_cases=[0,0,0]
 for mask in range(1,2**len(s)):
  ids={i for i in masks if mask&(1<<i)};modes=[s[i]for i in ids]
  present=set.union(*modes);universal=present==univ;whole=univ in modes
  pair=universal and all(any({i,j}<=a for a in modes)for i,j in e)
  merged=universal and all(i|j in ids for i in ids for j in ids)
  v=[1,bool(present),universal,whole,pair,pair and not whole,universal and not whole,merged]
  all_counts=[u+w for u,w in zip(all_counts,v)]
  if all((i in ids)==(j in ids)for i in masks for j in masks if len(s[i])==len(s[j])):
   uniform_cases[0]+=1
   if any(0<len(a)<n for a in modes):
    uniform_cases[1]+=1
    assert all(any(i in a and j not in a for a in modes) for i in p for j in p if i!=j)
    if not whole:uniform_cases[2]+=1
  for tests,arr,_ in stats.values():
   if all(mask&t in (0,t)for t in tests):
    for k,b in enumerate(v):arr[k]+=b
 assert all_counts==[int(a)for a in list(read('modes.csv')[n-1].values())[1:]]
 assert all_counts[2]==sum((-1)**j*math.comb(n,j)*(2**(2**(n-j))-1) for j in range(n+1))
 assert all_counts[3]==2**(2**n-1)
 for key,(_,v,ref) in stats.items():assert v==ref,(key,v,ref)
 print(n,'direct checks OK. Fully symmetric families, with a proper nonempty mode, and of those without full mode:',uniform_cases)
for n in range(1,5):count(n)
# Independent graph checks: use explicit sets of unordered pairs and count
# fixed structures by permutation cycles on edges.
for n in range(1,7):
 I=range(n);E=list(combinations(I,2));P=list(permutations(I));rlist=[r for r in read('graphs.csv')if int(r['n'])==n]
 total=0;images=set()
 for p in P:
  edges=set(E);cycles=0
  while edges:
   edge=next(iter(edges));cycles+=1
   while edge in edges:
    edges.remove(edge);edge=tuple(sorted(p[i]for i in edge))
  total+=2**cycles
 assert total==len(P)*len(rlist)
 for r in rlist:
  edges={e for j,e in enumerate(E)if int(r['graph'])&(1<<j)}
  allimages=[frozenset(tuple(sorted((p[i],p[j])))for i,j in edges)for p in P]
  assert not(images&set(allimages));images.update(allimages)
  aut=[p for p,q in zip(P,allimages)if q==edges]
  assert len(aut)==int(r['automorphisms'])
  reach={0}
  while True:
   before=reach.copy()
   for i,j in edges:
    if {i,j}&reach:reach|={i,j}
   if before==reach:break
  assert int(len(reach)==n)==int(r['connected'])
  fixed={m for m in range(1,2**n)if all(all(((m>>i)^(m>>p[i]))&1==0 for i in I)for p in aut)}
  assert fixed==set(map(int,r['P_masks'].split()))
  assert (len(fixed)==1)==(len({p[0]for p in aut})==n)
 assert len(images)==2**len(E)
 print('n=',n,'graph checks OK')
