from math import prod
from itertools import combinations
from collections import Counter
import csv
def bell(n):
 from math import comb
 b=[1]
 for i in range(n):b.append(sum(comb(i,j)*b[j] for j in range(i+1)))
 return b[n]
sets=set()
for r in csv.DictReader(open('blocks.csv')):
 c=r['classes'];n=int(r['n']);assert len(c)==n
 s=tuple((i,j) for i,j in combinations(range(n),2) if c[i]==c[j])
 assert (n,s) not in sets
 sets.add((n,s));sizes=list(Counter(c).values())
 assert int(r['invariant'])==1<<len(sizes)
 assert int(r['possible_everywhere'])==prod((1<<z)-1 for z in sizes)
 assert int(r['true_everywhere'])==1
assert all(sum(m==n for m,s in sets)==bell(n) for n in range(1,7))
print('partition coverage OK',len(sets))
R=list(csv.DictReader(open('presence.csv')))
for n in range(1,5):
 d=[r for r in R if int(r['n'])==n];p=1<<n
 assert len(d)==(p-1)*p
 assert sum(int(r['bridge']) for r in d)==3**n-p
 assert sum(int(r['invariant']) for r in d)==2*(p-1)
 assert sum(int(r['invariant'])*int(r['bridge']) for r in d)==p-1
print('presence counts OK',len(R))
