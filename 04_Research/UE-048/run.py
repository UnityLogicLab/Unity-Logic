"""Exact enumeration, Python >=3.9, standard library only."""
from collections import Counter,defaultdict
from itertools import combinations,permutations
import csv
def histories(nodes):
    return list(permutations([''.join(p) for p in combinations(nodes,2)],3))
def local(h,nodes):
    return tuple(''.join(e.replace(n,'') for e in h if n in e) for n in nodes)
def observe(h):
    logs=local(h,'ABCD')
    return [len(h),tuple(map(len,logs)),tuple(sorted(h)),logs,logs[1:],h]
def score(groups,f):
    return sum(max(Counter(map(f,g)).values()) for g in groups)
def check(ok):
    if not ok: raise ValueError('failed control')
def output(name,rows):
    with open(name+'.csv','w',newline='',encoding='utf-8') as f:
        csv.writer(f).writerows(rows)
H=histories('ABCD')
check(len(H)==120)
names=['total','degrees','edges','local','without_A','journal']
output('Histories',[['history']+names]+[[' '.join(h)]+observe(h) for h in H])
rows=[['view','states','unique','best_full','best_first','best_AB','max_group','best_hidden_of_240']]
for i,name in enumerate(names):
    d=defaultdict(list)
    for h in H:d[observe(h)[i]].append(h)
    g=list(d.values())
    expanded=[[(h,b) for h in group for b in [0,1]] for group in g]
    rows.append([name,len(d),sum(len(x)==1 for x in g),score(g,lambda h:h),score(g,lambda h:h[0]),score(g,lambda h:'AB' in h),max(map(len,g)),score(expanded,lambda pair:pair[1])])
    if name=='local':
        output('Classes',[['A','B','C','D','size','histories']]+[list(k)+[len(v),' / '.join(map(' '.join,v))] for k,v in d.items()])
    print(rows[-1],Counter(map(len,g)))
output('Results',rows)
check(len({local(h,'ABC') for h in histories('ABC')})==6)
check(rows[-1][1:6]==[120]*5)
check(all(x[-1]==120 for x in rows[1:]))
# Independent check: connected components under adjacent disjoint swaps.
def reachable(h):
    seen={h};todo=[h]
    while todo:
        a=todo.pop()
        for j in (0,1):
            if set(a[j]).isdisjoint(a[j+1]):
                b=a[:j]+(a[j+1],a[j])+a[j+2:]
                if b not in seen:seen.add(b);todo.append(b)
    return seen
for h in H:
    check(reachable(h)=={k for k in H if local(h,'ABCD')==local(k,'ABCD')})
print('Controls OK')
# Exploratory analysis after the planned run: connected vs disconnected.
def connected(h):
    # Three distinct edges on four vertices. Disconnection requires a triangle.
    return len(set(''.join(h)))==4
extra=[['observers','states','best_connected','best_history','can_infer_connected','can_infer_history']]
for k in range(1,5):
    for subset in combinations('ABCD',k):
        d=defaultdict(list)
        for h in H:d[local(h,subset)].append(h)
        g=list(d.values())
        extra.append([''.join(subset),len(g),score(g,connected),score(g,lambda h:h),sum(len(a) for a in g if len(set(map(connected,a)))==1),sum(len(a)==1 for a in g)])
output('Subsets',extra)
# Sensitivity: count no longer known; 2 or 3 different interactions.
short=list(permutations([''.join(p) for p in combinations('ABCD',2)],2))
mixed=H+short
out=[['records','histories','unambiguous_edge_set']]
for nodes in ['A','AB','ABC','ABCD']:
    d=defaultdict(list)
    for h in mixed:d[local(h,nodes)].append(h)
    out.append([nodes,len(mixed),sum(len(g) for g in d.values() if len(set(map(frozenset,g)))==1)])
output('Sensitivity',out)
print(out)
