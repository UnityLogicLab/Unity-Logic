from itertools import combinations
from collections import Counter
import csv
edges=list(combinations(range(4),2))
def history(m,s):
 v=tuple(int(i==s) for i in range(4));history=[]
 for t in range(8):
  z=[0]*4
  for k,(a,b) in enumerate(edges):
   if m>>k&1:
    z[a]+=v[b];z[b]+=v[a]
  v=tuple(z);history.append(v)
 return tuple(history)
def connected(m):
 visited={0}
 for k in history(m,0)[:3]:visited.update(i for i,j in enumerate(k) if j)
 return len(visited)==4
H=[[history(m,i) for i in range(4)] for m in range(64)]
types=[r['class'] for r in csv.DictReader(open('graphs.csv'))]
with open('pulse.csv','w',newline='') as o:
 w=csv.writer(o);w.writerow(['mask','connected','start','step','A','B','C','D'])
 for m in range(64):
  for i,h in enumerate(H[m]):
   for t,v in enumerate(h):w.writerow([m,int(connected(m)),i,t+1,*v])
for domain in [list(range(64)),[m for m in range(64) if connected(m)]]:
 print('domain',len(domain))
 for n in [1,2,3]:
  for t in [1,2,3,4,8]:
   obs={m:tuple(x[:t] for x in H[m][:n]) for m in domain}
   counts=Counter(obs.values())
   print(n,t,len(counts),sum(v==1 for v in counts.values()),max(counts.values()),len({(obs[m],types[m]) for m in domain})==len(counts))
  if n==1:
   for a,b in combinations(domain,2):
    if obs[a]==obs[b] and types[a]!=types[b]:print('example',a,b,obs[a]);break
