from math import factorial as fac,comb
import csv
def require(condition):
    if not condition: raise ValueError("mismatch")
def rows(name):
    with open(name+'.csv') as f:return [list(map(int,r)) for r in list(csv.reader(f))[1:]]
data=rows('Results');require([r[0] for r in data]==list(range(2,7)))
for n,*a in data:
    d=sum((-1)**i*comb(n,i)*fac(n-i) for i in range(n+1))
    require(a==[n**n,fac(n),n**n-fac(n),(n-1)**n,(n-1)**n-d,fac(n),0,0])
# Alternative count of periodic vertices
# by enumerating cycle membership directly from each start.
from itertools import product
from collections import Counter
c=Counter()
for n in range(2,7):
    for f in product(range(n),repeat=n):
        k=0
        for x in range(n):
            y=f[x]
            for _ in range(n):
                if x==y:
                    k+=1;break
                y=f[y]
        c[n,k]+=1
require(rows('Cores')==[[n,k,v] for (n,k),v in sorted(c.items())])
print('PASS',sum(c.values()))
