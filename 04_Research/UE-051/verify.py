import itertools as it,collections,csv
def require(ok):
    if not ok:raise RuntimeError('verification failed')
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))
tot={''.join(p):frozenset(x+y for x,y in it.combinations(p,2)) for p in it.permutations('ABCD')}
orders=set(tot.values())
for r in tot.values():orders.update([r&s for s in orders])
rows=read('Orders')
require(len(orders)==len(rows)==len({r['relations'] for r in rows}))
cnt=collections.Counter()
for row in rows:
    s=frozenset(row['relations'].split())
    require(s in orders)
    ext={p for p,r in tot.items() if s<=r}
    require(ext==set(row['extensions'].split()) and len(ext)==int(row['count']))
    cnt[len(ext)]+=1
    require(row['AB']==('AB' if 'AB' in s else 'BA' if 'BA' in s else '?'))
    require((row['all_before_D']=='True')==all(p[-1]=='D' for p in ext))
    require(int(row['chains'])==sum(sum(x in q and y in q for x,y in s)==3 for q in it.combinations('ABCD',3)))
require(dict(cnt)=={int(r['extensions']):int(r['orders']) for r in read('Summary')})
print('PASS',len(orders))
