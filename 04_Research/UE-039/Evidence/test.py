import csv
from itertools import product
def power(n):
 for m in range(1<<n):
  yield {i for i in range(n) if m>>i&1}
def save(name,cols,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
roles=[]
for n in range(1,5):
 v=range(n);D={n*i+i for i in v};all_y=off=nonself=selfonly=0
 for r in power(n*n):
  if not r:continue
  all_y+=1
  off+=int(not r&D)
  nonself+=int(0 not in r)
  selfonly+=int(r<=D)
 assert (all_y,off,nonself,selfonly)==(2**(n*n)-1,2**(n*n-n)-1,2**(n*n-1)-1,2**n-1)
 roles.append((n,all_y,off,nonself,selfonly))
save('roles','n nonempty no_self_anywhere no_self_at_0 diagonal_only_nonempty',roles)
print(roles)
profiles=[]
for n in range(1,11):
 v=set(range(n));full=partial=uniform=blank=0
 for a in power(n):
  blank+=int(not a);full+=int(a==v);partial+=int(bool(a) and a!=v)
  invariant=all(((i in a)==(j in a)) for i in v for j in v)
  uniform+=int(invariant and bool(a))
 assert (blank,partial,full,uniform)==(1,2**n-2,1,1)
 profiles.append((n,blank,partial,full,uniform))
save('scope','n empty partial full nonempty_invariant',profiles)
print(profiles)
parts=set()
for t in product(range(3),repeat=3):
 u=tuple(t.index(i) for i in t)
 parts.add(u)
assert len(parts)==5
save('identity','B A H same_BA classes',[(a,b,c,int(a==b),len({a,b,c})) for a,b,c in sorted(parts)])
print(sorted(parts))
