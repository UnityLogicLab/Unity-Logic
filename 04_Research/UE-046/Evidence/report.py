import pandas as pd,numpy as np
from assess import R
a=pd.read_csv('regions.csv')
out=[]
for k,dt,n in [(.16,.1,32),(.32,.1,32),(.64,.1,32),(.32,.05,8)]:
 for m in ['adaptive','fixed','blind','uncoupled']:
  q=a[(a.K==k)&(a.dt==dt)&(a['mode']==m)]
  out.append([k,dt,n,m,len(q),q.seed.nunique(),q.pass_all.sum(),q[q.pass_all].seed.nunique()])
s=pd.DataFrame(out,columns='K dt trials mode candidates runs_with_candidate passing_groups runs_pass'.split())
print(s.to_string(index=False));s.to_csv('summary.csv',index=False)
z=np.load('sim0.32_0.1.npz');A=z['A'];T=z['t'];b=np.load('continued.npz');B=b['A'];X=b['t']
d=a[(a.K==.32)&(a.dt==.1)&(a['mode']=='adaptive')&a.pass_all].copy()
r=[]
for i,o in d.iterrows():
 g=list(map(int,o.nodes.split('-')));j=o.seed
 fr=B[j][:,g][:,:,g].sum((1,2))/(4*len(g))
 r.append([R(T[j,500:,2][:,g]),R(T[j,500:,1][:,g]),fr.min(),R(X[j,-100:][:,g]),R(T[j,500:,0]),R(T[j,500:,0][:,np.setdiff1d(np.arange(32),g)])])
d[['fixed_R','blind_R','min_share','continued_R','global_R','rest_R']]=r
d['persistent']=(d.min_share>=.75)&(d.continued_R>=.90)
d.to_csv('branches.csv',index=False)
print(d.median(numeric_only=True));print(d.groupby('persistent').seed.nunique())
for col in ['fixed_R','blind_R','global_R','rest_R']:print(col,d[d[col]<.9].seed.nunique())
for h in [.85,.9,.95]:
 q=a[(a.K==.32)&(a.dt==.1)&(a['mode']=='adaptive')]
 print(h,q[(q.start<.75)&(q.before<h)&(q['first']>=h)&(q['last']>=h)&(q.isolated>=h)&(q.free<h)].seed.nunique())
print(d[d.persistent].head(2).T)
