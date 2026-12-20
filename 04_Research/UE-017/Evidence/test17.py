"""Run using python3 test17.py, standard library. Directed edges are sets."""
from itertools import product,combinations,permutations
from collections import Counter,defaultdict
from pathlib import Path
import csv,random
here=Path(__file__).resolve().parent
def save(file,header,rows):
 with (here/file).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def encode(objects,facts):
 B=set(objects);D=set();R=set()
 def new():
  a=len(B);B.add(a);return a
 assert B==set(range(len(B)))
 for j,t in sorted(facts):
  assert j>=1 and t and set(t)<=objects
  root=new();D.add(root)
  for _ in range(j):R.add((new(),root))
  last=root
  for entity in t:
   slot=new();R.add((last,slot));R.add((slot,entity));last=slot
 return B,D,R
def shuffle(graph,rng):
 b,d,r=graph;q=sorted(b);rng.shuffle(q)
 return set(q),{q[i]for i in d},{(q[i],q[j])for i,j in r},q
def decode(B,R):
 out={i:set()for i in B};inc=Counter()
 for i,j in R:out[i].add(j);inc[j]+=1
 obj={i for i in B if not out[i]}
 tags={i for i in B-obj if not inc[i]}
 roots={j for i in tags for j in out[i]}
 facts=set()
 for root in roots:
  j=inc[root];slot,=out[root];t=[]
  while True:
   ent,=out[slot]&obj;t.append(ent)
   tail=out[slot]-obj
   if not tail:break
   slot,=tail
  facts.add((j,tuple(t)))
 return obj,roots,facts
rng=random.Random(1701)
def from_edges(Rplus):
 B={i for i,j in Rplus if i==j}
 return decode(B,{(i,j)for i,j in Rplus if i!=j})
def check(n,facts):
 b,d,r,q=shuffle(encode(set(range(n)),facts),rng)
 assert not any(i==j for i,j in r)
 obj,roots,g=from_edges(r|{(i,i)for i in b})
 assert roots==d and obj==set(q[:n]) and g=={(j,tuple(q[i]for i in t))for j,t in facts}
def tensors(k):
 T=list(product((0,1),repeat=k));groups=[Counter()for i in range(k)]
 masks=[[sum(1<<i for i,t in enumerate(T) if all(t[a]==0 for a in pick))for pick in combinations(range(k),order)] for order in range(1,k+1)]
 # For each subset, count tuples whose entries on that subset are zero.
 # Together with total these determine all marginal cells by inclusion-exclusion.
 allrows=[]
 for val in range(1<<len(T)):
  check(2,{(1,t) for i,t in enumerate(T)if val>>i&1})
  key=[val.bit_count()]
  for z,ms in enumerate(masks):
   key.extend((val&m).bit_count()for m in ms);groups[z][tuple(key)]+=1
  if k==3:allrows.append([format(val,'08b')[::-1],*key])
 if k==3:save('binary3.csv','facts_000_to_111 total A0 B0 C0 AB00 AC00 BC00 ABC000',allrows)
 for z,g in enumerate(groups):
  yield [k,z+1,sum(g.values()),len(g),sum(n>1 for n in g.values()),sum(n for n in g.values()if n>1),max(g.values())]
 assert len(groups[-1])==1<<len(T)
def subsets(s):
 for k in range(len(s)+1):
  for t in combinations(sorted(s),k):yield frozenset(t)
def direct():
 views=['BDR','DR','BR','BD'];bins={v:defaultdict(set)for v in views}
 for b in subsets(range(3)):
  for d in subsets(b):
   for r in subsets(list(permutations(b,2))):
    target=(len(b),len(d),len(r))
    for v in views:bins[v][tuple(a for c,a in zip('BDR',(b,d,r))if c in v)].add(target)
 for v,g in bins.items():yield [v,len(g),sum(len(t)>1 for t in g.values())]
if __name__=='__main__':
 rows=list(tensors(3))+list(tensors(4));print(rows)
 save('marginals.csv','arity order systems groups ambiguous_groups affected max_size',rows)
 dr=list(direct());print(dr);save('deletion.csv','view distinct_views ambiguous_counts',dr)
 for n in (0,1,2,3):check(n,set())
 for n in (1,2,3,4,5):
  for _ in range(200):
   check(n,{(rng.randint(1,4),tuple(rng.randrange(n) for _ in range(rng.randint(1,6))))for z in range(rng.randint(0,16))})
 print('Round-trips 65792 + 1004. OK')
