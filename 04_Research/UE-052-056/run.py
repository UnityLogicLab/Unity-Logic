import itertools as it, csv,collections
from pathlib import Path
P=it.product
def save(n,head,rows):
    with open(f'studies/UE-0{n}/Results.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def st(x):return ''.join(map(str,x))
D=list(P(range(2),repeat=4))
a=[(st(x),st(y),sum(i!=j for i,j in zip(x,y))) for x,y in P(D,repeat=2)]
save(52,'first second disagreements',a);print(collections.Counter(t[-1] for t in a))
b=[]
for m in range(1,6):
 for f in P(range(m),repeat=4):
    b.append((m,st(f),int(len(set(f))==4),int(set(f[::2]).isdisjoint(f[1::2]))))
 print(m,*[sum(t[k] for t in b if t[0]==m) for k in (2,3)])
save(53,'capacity mapping exact parity',b)
save(54,'history now next previous_one memory',[(st(h),h[-1],'0|1',int(any(h[:-1])),st([h[-1],int(any(h[:-1]))])) for h in P(range(2),repeat=3)])
d=[]
for g in P(range(1,8),repeat=3):
 paths=[(0,)]
 for _ in range(3):paths=[p+(j,) for p in paths for j in range(3) if g[p[-1]]>>j&1]
 d.append((*g,len(paths),len({p[-1] for p in paths})))
save(55,'A B C paths endpoints',d)
print(collections.Counter(x[-1] for x in d),next((x,y) for x,y in P(d,repeat=2) if x[-2]>y[-2] and x[-1]<y[-1]))
save(56,'length all any_one sum last',[(n,len(H),len(set(map(any,H))),len(set(map(sum,H))),len({h[-1] for h in H})) for n in range(1,9) for H in [list(P(range(2),repeat=n))]])
