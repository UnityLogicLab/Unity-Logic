import itertools as it,csv,collections
P=list(it.combinations(range(5),2))
def update(x,w):
 field=[sum(w[min(i,j),max(i,j)]*x[j] for j in range(5) if i!=j) for i in range(5)]
 y=[(1 if v>0 else -1) if v else x[i] for i,v in enumerate(field)]
 return y,{(i,j):min(2,max(-2,w[i,j]+(y[i]*x[j]+y[j]*x[i])//2)) for i,j in P}
def trial(x,k,i,keep,new):
 w={e:2*k*x[e[0]]*x[e[1]] for e in P}
 u=list(x);u[i]=new[0];v=w.copy()
 for j,b in zip(sorted(set(range(5))-{i}-set(keep)),new[1:]):v[min(i,j),max(i,j)]=b
 for _ in range(6):u,v=update(u,v)
 return u==list(x) and v==w
with open('links.csv') as f:
 target={(int(r['type']),int(r['kept'])):int(r['returned']) for r in csv.DictReader(f)}
for k in (1,-1):
 for x in it.product((-1,1),repeat=5):
  for i in range(5):
   for m in range(5):
    for keep in it.combinations(sorted(set(range(5))-{i}),m):
     assert sum(trial(x,k,i,keep,new) for new in it.product((-1,1),repeat=5-m))==target[k,m]
for i,j in P:assert sum((v-u)%5 in (1,2) for u,v in [(i,j),(j,i)])==1
print('Verified all 64 target states, 5 sites and all 16 subsets per site. All 10 links can be reset once.')
