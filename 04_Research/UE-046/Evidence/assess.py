import numpy as np,pandas as pd,glob
from simulate import advance
names=['adaptive','blind','fixed','uncoupled']
def regions(A):
 adj=[sum(1<<int(j) for j in np.where(row)[0]) for row in A]
 sets={1<<i:adj[i] for i in range(32)}
 for size in range(2,8):
  new={}
  for g,n in sets.items():
   q=n&~g
   while q:
    b=q&-q;q-=b
    if g|b not in new:new[g|b]=n|adj[b.bit_length()-1]
  sets=new
  if size>=4:
   for g in sets:
    q=g;score=0
    while q:
     b=q&-q;q-=b
     k=(adj[b.bit_length()-1]&g).bit_count()
     if k<2:break
     score+=k
    if not q and k>=2 and score>=3*size:yield [j for j in range(32) if g>>j&1]
def R(t):
 return np.abs(np.exp(1j*t).mean(-1)).mean(0)
def evaluate(path):
 z=np.load(path);K,dt=map(float,path[3:-4].split('_'))
 A=z['A'];t=z['t'];w=z['w'];rows=[];tests=[]
 for s in range(len(w)):
  for m in range(4):
   for g in regions(A[s,-1,m]):
    n=len(g);B=A[s,:,m][:,g][:,:,g]
    a=t[s,:,m][:,g]
    fr=B.sum((1,2))/(4*n)
    row=[K,dt,s,names[m],'-'.join(map(str,g)),n,fr[0],fr[-1],R(a[:100]),R(a[500:]),R(a[500:550]),R(a[550:]),int(np.where(fr>=.75)[0][0])*10]
    rows.append(row)
    tests.append((B[-1],a[500],w[s,g],K if m!=3 else 0))
 if not rows:return []
 for size in range(4,8):
  ids=[i for i,q in enumerate(rows) if q[5]==size]
  if not ids:continue
  B,x,v,k=map(np.array,zip(*(tests[i] for i in ids)))
  x0=x.copy();r=[]
  for j in range(200):
   if j>=100:r.append(x)
   x=advance(x,B,v,k[:,None],dt,round(1/dt))
  ri=R(np.array(r));rf=R(x0[None]+np.arange(100,200)[:,None,None]*v[None])
  for i,y,b in zip(ids,ri,rf):rows[i].extend([y,b])
 return rows
if __name__=='__main__':
 import sys
 files=sorted(glob.glob('sim*.npz'))
 rows=[]
 for path in files:
  rows+=evaluate(path)
  print(path,len(rows),flush=True)
 d=pd.DataFrame(rows,columns='K dt seed mode nodes size start end before after first last born isolated free'.split())
 d['pass_all']=(d.start<.75)&(d.before<.90)&(d["first"]>=.90)&(d['last']>=.90)&(d.isolated>=.90)&(d.free<.90)
 d.to_csv('regions.csv',index=False)
 print(d.groupby(['K','dt','mode']).pass_all.agg(['size','sum']))
 print(d[d.pass_all].groupby(['K','dt','mode']).seed.nunique())
