from itertools import product
from collections import Counter
import csv
fields="n maps injective merging no_fixed no_fixed_merge all_have_past past_merge core_merge".split()
with open("Results.csv","w",newline="") as out,open("Cores.csv","w",newline="") as cores:
    w=csv.writer(out);w.writerow(fields)
    c=csv.writer(cores);c.writerow(['n','core_size','maps'])
    for n in range(2,7):
        counts=[0]*8
        sizes=Counter()
        X=set(range(n))
        for f in product(range(n),repeat=n):
            inj=len(set(f))==n
            past=all(x in f for x in X)
            moving=all(f[x]!=x for x in X)
            s=X
            for step in range(n):
                t={f[x] for x in s}
                if t==s:break
                s=t
            sizes[len(s)]+=1
            flags=[1,inj,not inj,moving,moving and not inj,past,past and not inj,len({f[x] for x in s})!=len(s)]
            counts=[a+b for a,b in zip(counts,flags)]
        w.writerow([n]+counts);print(n,counts)
        for k,v in sorted(sizes.items()):c.writerow([n,k,v])
