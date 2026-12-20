import csv,itertools as it,collections
V='ABCD'
pairs=list(it.permutations(V,2))
triples=list(it.permutations(V,3))
totals=[''.join(p) for p in it.permutations(V)]
counts=collections.Counter()
rows=[]; tests=0
for bits in it.product((0,1),repeat=12):
    R={p for p,b in zip(pairs,bits) if b}
    if any((y,x) in R for x,y in R):continue
    if any((x,y) in R and (y,z) in R and (x,z) not in R for x,y,z in triples):continue
    past={x:{y for y in V if (y,x) in R} for x in V}
    for b,c in R:
        if not past[b]<=past[c]:raise ValueError("past")
    t=sum(len(past[b]) for b,c in R)
    tests+=t
    ext=[p for p in totals if all(p.index(a)<p.index(b) for a,b in R)]
    counts[len(ext)]+=1
    ab='AB' if ('A','B') in R else 'BA' if ('B','A') in R else '?'
    rows.append([' '.join(sorted(x+y for x,y in R)),len(ext),' '.join(ext),ab,t,len(past['D'])==3])
with open('Orders.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('relations count extensions AB chains all_before_D'.split());w.writerows(rows)
with open('Summary.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['extensions','orders']);w.writerows(sorted(counts.items()))
print(len(rows),counts,tests,collections.Counter(r[3] for r in rows),collections.Counter(r[1] for r in rows if r[-1]))
