"""UE-ORG-001 territorial Congress toy model: exact enumeration of 4096 votes."""
from itertools import product
from pathlib import Path
import csv
from math import isclose
OUT=Path(__file__).parent
# 12 communities with one representative each, unequal regional sizes.
REGIONS=((0,1,2,3,4,5),(6,7,8),(9,10),(11,))
def decision(votes):
    count=sum(votes)
    regions=sum(sum(votes[i] for i in r)>len(r)/2 for r in REGIONS)
    return count>=8, count>=8 and regions>=3, count,regions
def evaluate(p,forced=()):
    single=dual=mass=0.
    for votes in product((0,1),repeat=12):
        w=1.
        for i,x in enumerate(votes):
            w *= int(x==1) if i in forced else (p if x else 1-p)
        a,b,_,_=decision(votes);mass+=w;single+=w*a;dual+=w*b
    assert isclose(mass,1,abs_tol=1e-10)
    return single,dual
rows=[]
for p in (.2,.5,.67,.8,.9):
    for name,forced in (("independent",()),("largest_region_captured",tuple(range(6))),("concentrated_8",tuple(range(8))),("spread_8",(0,1,2,3,6,7,9,10))):
        a,b=evaluate(p,forced)
        rows.append(dict(honest_vote_yes_probability=p,scenario=name,single_supermajority=a,dual_supermajority=b))
with open(OUT/"congress.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for p in (.2,.8):
    for r in rows:
        if r["honest_vote_yes_probability"]==p: print(r["scenario"],p,round(r["single_supermajority"]*100,3),round(r["dual_supermajority"]*100,3))
# Witness: 8 supporters concentrated in only 2 regions, versus 8 dispersed in 3.
for forced in ((0,1,2,3,4,5,6,7),(0,1,2,3,6,7,9,10)):
    print("coalition",forced,decision(tuple(int(i in forced) for i in range(12))))
