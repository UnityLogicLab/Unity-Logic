import csv,glob
from collections import deque
from itertools import combinations
def flow(team,cap):
 end=7+len(team);size=end+1
 G=[[0]*size for _ in range(size)]
 for i,d in enumerate(D,1):
  G[0][i]=d
  for j,m in enumerate(team,7):
   if 'ABCDEF'[i-1] in m:G[i][j]=sum(D)
 for j in range(7,end):G[j][end]=cap
 val=0
 while True:
  par={0:0};q=deque([0])
  while q and end not in par:
   a=q.popleft()
   for b,w in enumerate(G[a]):
    if w and b not in par:par[b]=a;q.append(b)
  if end not in par:return val,[G[j][1:7] for j in range(7,end)]
  b=end;y=sum(D)
  while b:y=min(y,G[par[b]][b]);b=par[b]
  b=end
  while b:
   a=par[b];G[a][b]-=y;G[b][a]+=y;b=a
  val+=y
def verify(tt,k):
 assert all(flow(t,k)[0]==sum(D) for t in tt)
 assert any(flow(t,k-1)[0]<sum(D) for t in tt)
def cov(t):return sum(v for a,b,v in jobs if any(a in x for x in t) and any(b in x for x in t))
N=0
for name in sorted(glob.glob('*_*x*.csv')):
 w=[1]*6 if name.startswith('equal') else [5,4,3,2,1,1]
 D=[x*(sum(w)-x) for x in w]
 jobs=[(a,b,i*j) for (a,i),(b,j) in combinations(zip('ABCDEF',w),2)]
 for r in csv.DictReader(open(name)):
  t=r['team'].split();tt=[t[:i]+t[i+1:] for i in range(len(t))]
  assert cov(t)==int(r['F']) and min(map(cov,tt))==int(r['R'])
  if int(r['peak'])>=0:verify([t],int(r['peak']))
  if int(r['peak_after'])>=0:verify(tt,int(r['peak_after']))
  N+=1
print('Verified team/scenario rows',N)
D=[55,48,39,28,15,15]
for t in ['ABC ADE BDF CEF','ABC ACD BEF DEF','ABC ABC DEF DEF']:
 for i in range(-1,4):
  u=t.split();missing='none' if i<0 else u.pop(i)
  k=next(k for k in range(50,201) if flow(u,k)[0]==200)
  print(t,missing,k,flow(u,k)[1])
