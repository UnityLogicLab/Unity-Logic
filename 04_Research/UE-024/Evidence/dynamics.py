"""Fixed labelled coordinates. Every map is a permutation of eight global states."""
from itertools import permutations
from collections import Counter
from pathlib import Path
from math import factorial
import csv
V=range(8);hist=Counter()
for T in permutations(V):
 arcs=0
 for i in range(3):
  changed=0
  for x in V:changed|=T[x]^T[x^(1<<i)]
  for j in range(3):
   if i!=j and changed>>j&1:arcs|=1<<(3*i+j)
 intact=all(any((arcs>>(3*i+j))&1 for i in range(3)for j in range(3)if (i==k)!=(j==k))for k in range(3))
 split=any(all((T[x]^T[y])&a==0 for a in (s,7^s)for x in V for y in V if not (x^y)&a)for s in (1,2,4))
 assert intact!=split
 hist[arcs,bool(intact)]+=1
with Path(__file__).with_name('dynamics.csv').open('w',newline='')as f:
 w=csv.writer(f);w.writerow('arcs integrated maps'.split());w.writerows((a,int(i),c)for (a,i),c in sorted(hist.items()))
k=sum(c for (a,i),c in hist.items()if i)
print('maps',sum(hist.values()),'inseparable',k,'split',40320-k)
assert 40320-k==3*factorial(2)*factorial(4)-2*factorial(2)**3
