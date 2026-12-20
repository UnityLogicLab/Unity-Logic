import numpy as np, pandas as pd
from itertools import combinations
G=np.load('graphs.npy')
H=np.load('history.npy')
d=pd.read_csv('results.csv').query('start==2 and threshold==2').reset_index(drop=True)
assert len(d)==len(G)==192
checks=[]
for idx,A in enumerate(G):
 assert np.all(A==A.T) and not np.trace(A) and np.all(A.sum(0)==4)
 B=A@A
 total=np.sum(np.triu(B>=2,1))
 assert total==d.live[idx]
 C=np.corrcoef(H[:,idx//4].T)
 assert abs((C*A).sum()/128-d.correlation[idx])<1e-10
 checks.append([idx//4,d.stage[idx],total])
pd.DataFrame(checks,columns=['seed','stage','pairs_with_two_shared_neighbors']).to_csv('audit.csv',index=False)
print('192/192 matched')
