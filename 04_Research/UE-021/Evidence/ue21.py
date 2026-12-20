"""UE-021. Python 3.10+, standard library only."""
from itertools import combinations, permutations,product
from collections import Counter
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
V='abc'
E=('ab','ac','bc')
def subsets(v):
 for k in range(1,len(v)+1):
  yield from combinations(v,k)
def csvout(name,head,rows):
 with (root/name).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def modes():
 for r in subsets(E):
  s=''.join(sorted(set(''.join(r))))
  for a in subsets(s):yield (s,''.join(a),r)
M=list(modes())
def profile(m):
 return tuple(tuple(sum(x in state[i] for state in m) for x in keys) for i,keys in enumerate((V,V,E)))
def fmt(p):return tuple(''.join(map(str,v)) for v in p)
def tag(t):
 s,a,r=t
 return s+'/'+a+'/'+'+'.join(r)
def canon(m):
 def relabel(t,p):
  s,a,r=t
  f=lambda z: ''.join(sorted(p[x] for x in z))
  return tag((f(s),f(a),tuple(sorted(map(f,r)))))
 return min(tuple(sorted(relabel(t,dict(zip(V,p))) for t in m)) for p in permutations(V))
def summary(name,L):
 P={profile(m)for m in L}
 return [name,len(L),len(P)]+[len({p[:i]+p[i+1:] for p in P}) for i in range(3)]
def inv(t):
 s,a,r=t
 if len(r)!=2:return a==s
 return len({sum(x in e for e in r) for x in a})==1 and all((x in a)==(y in a) for x,y in combinations(s,2) if sum(x in e for e in r)==sum(y in e for e in r)) or a==s
rows=[]
for k in (2,3):
 L=[m for m in combinations(M,k) if set(''.join(t[1]for t in m))==set(V)]
 rows.extend([summary(str(k)+'_'+key,[m for m in L if all(test(t) for t in m)])for key,test in [('all',lambda t:True),('tree',lambda t:len(t[2])<3),('full',lambda t:t[0]==t[1]),('symmetric',inv)]])
 if k==2:
  csvout('models.csv','mode1 mode2 B C R canonical1 canonical2',[[*map(tag,m),*fmt(profile(m)),*canon(m)]for m in L])
  print('isomorphism classes',len({canon(m) for m in L}))
  P=Counter(map(profile,L));print('multiplicity',Counter(P.values()))
  csvout('profiles.csv','B C R multiplicity',[(*fmt(p),c) for p,c in sorted(P.items())])
print('modes',len(M))
for row in rows:print(*row)
csvout('summary.csv','class models BCR CR BR BC',rows)
def cp(p):
 return min(tuple(tuple(s[keys.index(''.join(sorted(mapping[x] for x in key)))] for key in keys) for s,keys in zip(p,(V,V,E)))for mapping in (dict(zip(V,t))for t in permutations(V)))
iso=[]
for k in [2,3]:
 for restrict in (False,True):
  L=[m for m in combinations(M,k) if set(''.join(t[1]for t in m))==set(V) and (not restrict or all(map(inv,m)))]
  P={profile(m):m for m in L}
  def part(p,i):return cp(tuple(z if i!=j else (0,0,0) for j,z in enumerate(p)))
  iso.append([k, int(restrict),len(set(map(canon,L))),len(set(map(cp,P)))]+[len({part(p,i) for p in P}) for i in range(3)])
  if k==2 and restrict:
   for i in range(3):
    for p,q in combinations(P,2):
     if p[:i]+p[i+1:]==q[:i]+q[i+1:] and cp(p)!=cp(q):
      print(i,p,list(map(tag,P[p])),q,list(map(tag,P[q])));break
print(iso)
csvout('isomorphism.csv','k symmetric models BCR CR BR BC',iso)
for i in [-1,0,1,2]:
 lookup={}
 for m in L:
  p=profile(m)
  key=tuple(s for j,s in enumerate(p) if i!=j)
  if key in lookup and canon(m)!=canon(lookup[key]):
   h=lookup[key]
   print('witness',i,profile(h),list(map(tag,h)),p,list(map(tag,m)));break
  lookup[key]=m
def Q(m):return sum(s==a for s,a,r in m)
print('Q with isomorphism',len({(cp(profile(m)),Q(m)) for m in L}))
csvout('symmetric3.csv','mode1 mode2 mode3 B C R Q canonical1 canonical2 canonical3',[[*map(tag,m),*fmt(profile(m)),Q(m),*canon(m)]for m in L])
depth=[]
for k in range(1,14):
 D=[m for m in combinations(list(filter(inv,M)),k)if set(''.join(t[1]for t in m))==set(V)]
 depth.append([k,len(set(map(canon,D))),len(set(map(cp,map(profile,D)))),len({(cp(profile(m)),Q(m))for m in D})])
csvout('depth.csv','k models BCR BCRQ',depth)
print(depth)

for k in (2,3):
 D=[m for m in combinations(M,k) if set(''.join(t[1]for t in m))==set(V)]
 print('unrestricted k, models, BCRQ',k,len(set(map(canon,D))),len({(cp(profile(m)),Q(m))for m in D}))
