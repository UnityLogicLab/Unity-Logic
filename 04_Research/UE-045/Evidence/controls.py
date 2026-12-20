import numpy as np,pandas as pd
from scipy.sparse.csgraph import connected_components
src=open('experiment.py').read()
exec(src[src.index('def adapt'):src.index('def probe')])
G=np.load('graphs.npy').reshape(48,4,32,32)
H=np.load('history.npy')
d=pd.read_csv('results.csv').query('start==2 and threshold==2')
rows=[]
for s in range(48):
 r=np.random.default_rng(8000+s)
 A=G[s,0].copy();B=A.copy()
 n=int(d.query('seed==@s and stage in ["early","late"]').swaps.sum())
 for i in range(n):
  while not adapt(A,None,r,1):pass
 C=np.corrcoef(np.array([r.permutation(x) for x in H[:,s].T]))
 count=adapt(B,C,r,2000)
 rows.append([s,n,count,*[np.triu(Z@Z>=2,1).sum() for Z in [G[s,2],A,B]]])
q=pd.DataFrame(rows,columns=['seed','n','shuffled_n','late','matched','shuffled'])
q.to_csv('controls.csv',index=False)
print(q.sum(),(q.late>q.matched).sum(),(q.late>q.shuffled).sum())
