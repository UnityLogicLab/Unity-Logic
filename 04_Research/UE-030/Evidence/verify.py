import csv,itertools as it
from collections import Counter
rows=list(csv.DictReader(open('graphs.csv')))
w=list(csv.DictReader(open('panels.csv')))
assert len(rows)==64 and len(w)==381
def C(g):
 a,b,c,d,e,f=[g>>i&1 for i in range(6)]
 return a+b+c,a+d+e,b+d+f,c+e+f,b+c+d+e,a+c+d+f,a+b+e+f
graphs=[C(g) for g in range(64)]
for g,r in enumerate(rows):
 assert tuple(int(r['c'+str(i)]) for i in range(1,8))==graphs[g]
 assert sum(graphs[g])==4*bin(g).count('1')
for i,j in it.combinations(range(64),2):
 assert (sorted(graphs[i][:4])==sorted(graphs[j][:4]))==(rows[i]['class']==rows[j]['class'])
for p in w:
 I=[int(c)-1 for c in p['panel']]
 v=[tuple(x[i] for i in I) for x in graphs]
 if p['mode']=='common':v=[tuple(a-min(x) for a in x) for x in v]
 if p['mode']=='parity':v=[tuple(a&1 for a in x) for x in v]
 h=Counter(v)
 assert len(h)==int(p['distinct']) and max(h.values())==int(p['max_group'])
 assert int(p['type_recovered'])==int(len(set((v[i],tuple(sorted(graphs[i][:4]))) for i in range(64)))==len(h))
print('64 graphs, 381 panels verified')
for missing in [0,6]:
 for i,j in it.combinations(range(64),2):
  a=graphs[i];b=graphs[j]
  if all(a[k]+2==b[k] for k in range(7) if k!=missing):
   print(missing,i,j,a,b);break
print('known, type only',[p['panel'] for p in w if len(p['panel'])==4 and int(p['type_recovered'])])
print('star and K4',graphs[7],graphs[63])
