"""UE-049. Exhaustive enumeration. No external dependencies."""
from itertools import product,permutations
from collections import Counter
import csv
def check(b):
    if not b: raise RuntimeError('failed exact check')
def reads(v):
    h=len(v)//2
    return set(v[:h]).isdisjoint(v[h:])
def decoder(v):
    return any(all(bits[x]==(i>=2) for i,x in enumerate(v))
               for bits in product(range(2),repeat=4))
def csvfile(name,fields,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def code(f): return ''.join(map(str,f))
four=tuple(range(4))
rows=[];summary=[]
for t in (1,2,3):
    counts=Counter()
    for f in product(four,repeat=4):
        v=four
        for _ in range(t):v=tuple(f[x] for x in v)
        a=tuple(x//2 for x in v);b=tuple(x%2 for x in v)
        full=reads(v);rev=len(set(f))==4
        influence=any(b[r]!=b[r+2] for r in (0,1))
        check(all(reads(w)==decoder(w) for w in (v,a,b)))
        check(not rev or full)
        flags=[rev,full,full and not rev,reads(a),reads(b),full and not reads(a) and not reads(b),influence,influence and not reads(b)]
        rows.append([t,code(f),code(v)]+list(map(int,flags)))
        counts.update(i for i,x in enumerate(flags) if x)
    summary.append([t]+[counts[i] for i in range(8)])
fields='permutation full full_nonpermutation A B joint_only influence_B influence_B_no_decoder'
csvfile('Maps','step map output '+fields,rows)
csvfile('Summary','step '+fields,summary)
check(summary[0][1:6]==[24,84,60,32,32])
check(reads(four) and not reads([0]*4))
swap=(0,1,3,2)
check(tuple(swap[x] for x in swap)==four)
# Every output pair is a projection of a three-bit permutation.
def mask(p,m):return tuple(x&m for x in p)
pairs=(6,5,3)
hist=Counter();hidden=[];dist=Counter()
for p in permutations(range(8)):
    check(reads(p))
    n=sum(reads(mask(p,m)) for m in pairs)
    hist[n]+=1
    if n==0:
        def best(m):
            a,b=[Counter(mask(half,m)) for half in (p[:4],p[4:])]
            return sum((a|b).values())
        hits=max(map(best,pairs));dist[hits]+=1
        hidden.append([code(p),hits])
check(sum(hist.values())==40320 and dist[4]==1152)
csvfile('Pairs','readable_pairs permutations',sorted(hist.items()))
csvfile('JointOnly','permutation best_hits_of_8',hidden)
print(fields,summary,hist,dist)
