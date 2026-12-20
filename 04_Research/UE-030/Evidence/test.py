import csv,itertools as it
from collections import Counter
V=range(4);edges=list(it.combinations(V,2))
cuts=[(0,),(1,),(2,),(3,),(0,1),(0,2),(0,3)]
graphs=[{e for i,e in enumerate(edges) if m>>i&1} for m in range(64)]
def canon(g):
 return min(sum(1<<edges.index(tuple(sorted((p[i],p[j])))) for i,j in g) for p in it.permutations(V))
iso=list(map(canon,graphs))
C=[tuple(sum((i in a)!=(j in a) for i,j in g) for a in cuts) for g in graphs]
def sig(v,mode):
 if mode=='known':return v
 if mode=='common':return tuple(a-v[0] for a in v)
 if mode=='parity':return tuple(a%2 for a in v)
def check(panel,mode):
 codes=[sig(tuple(v[i] for i in panel),mode) for v in C]
 counts=Counter(codes)
 types=len(set(zip(codes,iso)))==len(counts)
 return len(counts),max(counts.values()),int(types)
modes=['known','common','parity']
with open('panels.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['panel','mode','distinct','max_group','type_recovered'])
 for k in range(1,8):
  for mode in modes:
   stats=Counter()
   for P in it.combinations(range(7),k):
    r=check(P,mode);w.writerow([''.join(str(i+1) for i in P),mode,*r])
    stats['exact']+=r[0]==64;stats['type']+=r[2];stats['best']=max(stats['best'],r[0])
   print(k,mode,dict(stats))
with open('graphs.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['mask','class',*['c'+str(i+1) for i in range(7)]])
 for m,v in enumerate(C):
  w.writerow([m,iso[m],*v])
  for b in range(-10,11):
   y=[a+b for a in v];z=sum(y[:4])-sum(y[4:])
   assert z==b
   for i,j in edges:
    a=cuts.index((i,j) if i==0 else tuple(sorted(set(V)-{i,j})))
    assert y[i]+y[j]-y[a]-z==2*((i,j) in graphs[m])
print('types',len(set(iso)))
for mode in modes:
 hist=Counter()
 for x,y in it.combinations(C,2):
  delta=[a-b for a,b in zip(x,y)]
  d={'known':sum(v!=0 for v in delta),'common':7-max(Counter(delta).values()),'parity':sum(v%2 for v in delta)}[mode]
  hist[d]+=1
 print(mode,sorted(hist.items()))
print('panels of six common', [check(P,'common') for P in it.combinations(range(7),6)])
