import csv,itertools,collections,math
def check(x):
    if not x:raise RuntimeError('mismatch')
def data(n):
    with open(n+'.csv') as f:return list(csv.DictReader(f))
def recover(v):
    return all(v[i]!=v[j] for i in (0,1) for j in (2,3))
records=data('Maps')
check(len(set((r['map'],r['step']) for r in records))==len(records)==768)
for r in records:
    f=list(map(int,r['map']))
    v=[(x,f[x],f[f[x]],f[f[f[x]]])[int(r['step'])] for x in range(4)]
    check(v==list(map(int,r['output'])))
    a,b=[[x>>k&1 for x in v] for k in (1,0)]
    p=len(set(f))==4
    i=b[:2]!=b[2:]
    check(list(map(int,list(r.values())[3:]))==[p,recover(v),recover(v) and not p,recover(a),recover(b),recover(v) and not(recover(a) or recover(b)),i,i and not recover(b)])
for r in data('Summary'):
    check(all(int(r[k])==sum(int(s[k]) for s in records if s['step']==r['step']) for k in list(r)[1:]))
# Count 70 balanced labelings of cube vertices. Dropping bit k merges four pairs.
bins=collections.Counter();groups={}
for c in itertools.combinations(range(8),4):
    scores=[4+sum((x in c)==((x+w) in c) for x in range(8) if not x&w) for w in (1,2,4)]
    bins[scores.count(8)]+=576
    if max(scores)<8:groups[c]=max(scores)
check(bins=={int(r['readable_pairs']):int(r['permutations']) for r in data('Pairs')})
j=data('JointOnly')
check(len(j)==len(set(r['permutation'] for r in j))==len(groups)*576)
for r in j:
    p=tuple(map(int,r['permutation']))
    check(sorted(p)==list(range(8)) and groups[tuple(sorted(p[:4]))]==int(r['best_hits_of_8']))
print('PASS',bins,collections.Counter(groups.values()))
