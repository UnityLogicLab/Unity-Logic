import numpy as np, csv,itertools
G=np.load('graphs.npy').reshape(48,4,32,32)
I=np.eye(32,dtype='int8')[np.array(list(itertools.combinations(range(32),2)))].sum(1,dtype='int8')
with open('sequential.csv','w') as f:
 c=csv.writer(f);c.writerow(['seed','order','stage','live','new','distinct'])
 for s in range(48):
  for r in range(5):
   order=np.random.default_rng(5000+s*5+r).permutation(32)
   for t,A in zip(['late','control'],G[s,2:]):
    X=I.copy()
    for _ in range(100):
     Y=X.copy()
     for i in order:X[:,i]=X[:,A[i]>0].sum(1)>=2
     if np.array_equal(X,Y):break
    assert np.array_equal(X,X@A>=2)
    c.writerow([s,r,t,X.any(1).sum(),(X>I).any(1).sum(),len(np.unique(X[X.any(1)],axis=0))])
