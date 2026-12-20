"""UE-020. Run with Python 3.10+, assertions enabled."""
import csv
from itertools import product,combinations,permutations
from pathlib import Path
base=Path(__file__).resolve().parent
def save(name,head,rows):
 with (base/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def subsets(V):
 for k in range(1,len(V)+1):
  yield from combinations(V,k)
def drop(s,i):return s[:i]+s[i+1:]
V=[''.join(s) for s in product('01',repeat=3)]
full=lambda f: all('1' in z for z in zip(*f))
def pair(f):return all(len({drop(s,i) for s in f})==4 for i in range(3))
raw=[f for f in subsets(V) if all(len(set(z))==2 for z in zip(*f))]
save('pilot','family all_pairs restricted_all_pairs',[(' '.join(f),int(pair(f)),int(pair(f) and len(f)<8)) for f in raw])
assert (len(raw),sum(map(pair,raw)))==(193,35)
W=[s for s in V if s[0]=='1' or s=='000']
data=[];families=[]
for f in subsets(W):
 P=''.join(map(max,zip(*f)))
 for a in f:
  status=''.join(str(int(x)+int(y)) for x,y in zip(P,a))
  data.append((' '.join(f),P,a,status))
 if full(f):
  tests=[int(all(a[i]<=a[j] for a in f)) for i,j in [(0,1),(0,2),(1,2),(2,1)]]
  families.append((' '.join(f),int('111' in f),*tests,tests[2]*tests[3],tests[0]*tests[1]))
save('states','F P A status',data)
save('families','F joint B_implies_C B_implies_R C_implies_R R_implies_C C_iff_R all_iff',families)
for univ,expected in [(False,[80,14,9,6,6]),(True,[60,5,4,3,3])]:
 s=[r[-1] for r in data if not univ or r[1]=='111']
 counts=[len(s),len(set(s))]+[len({drop(a,i) for a in s})for i in range(3)]
 print('universal',univ,counts);assert counts==expected
totals=[sum(x) for x in list(zip(*families))[1:]]
print('families',len(families),totals)
assert len(families)==20 and totals==[16,4,4,8,8,4,2]
rows=[];summary=[]
for n in range(2,6):
 U=range(n); pairs=list(combinations(U,2));perms=list(permutations(U));g=t=h=0
 for bits in product((0,1),repeat=len(pairs)):
  E={e for e,b in zip(pairs,bits) if b}
  S={0}
  for _ in U:
   for e in E:
    if S.intersection(e):S.update(e)
  if len(S)!=n:continue
  aut=[p for p in perms if all(tuple(sorted((p[i],p[j])))in E for i,j in E)]
  k=len({frozenset(p[i] for p in aut)for i in U})
  all_count=sym=both=0
  for w in product((1,2,3),repeat=n):
   if not (any(z&1 for z in w) and any(z&2 for z in w)):continue
   all_count+=1
   sym+=all(all(w[i]==w[p[i]] for i in U)for p in aut)
   both+=int(all(z==3 for z in w))
  assert (all_count,sym,both)==(3**n-2,3**k-2,1)
  rows.append((n,''.join(map(str,bits)),k,all_count,sym,both))
  t+=all_count;h+=sym;g+=1
 summary.append((n,g,t,h,t-g,h-g))
print(summary)
assert [sum(x)for x in list(zip(*summary))[1:]]==[771,178557,33399,177786,32628]
save('graphs','n edges orbits total invariant both',rows)
save('summary','n connected total invariant partial partial_invariant',summary)
print('OK')
