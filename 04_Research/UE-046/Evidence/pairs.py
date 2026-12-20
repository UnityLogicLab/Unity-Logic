import pandas as pd,numpy as np,itertools
d=pd.read_csv('branches.csv')
T=np.load('continued.npz')['t']
print(d.persistent.sum())
m=d[d.persistent & (d.fixed_R<.9)&(d.blind_R<.9)&(d.rest_R<.9)]
print(len(m),m.seed.nunique())
rows=[]
for s,g in d[d.persistent].groupby('seed'):
 for a,b in itertools.combinations(g.nodes,2):
  i,j=[list(map(int,x.split('-'))) for x in (a,b)]
  if set(i)&set(j):continue
  u=T[s,-1]-T[s,0]
  cycles=abs(u[i].mean()-u[j].mean())/(2*np.pi)
  rows.append([s,a,b,cycles])
p=pd.DataFrame(rows,columns=['seed','left','right','turns'])
print(p.seed.nunique(),p[p.turns>=1].seed.nunique(),p[p.turns>=1].head())
p.to_csv('pairs.csv',index=False)
