"""Projection test. Vertices are labelled 0,1,2. Edges 01,02,12."""
import csv,itertools
from pathlib import Path
edges=list(itertools.combinations(range(3),2))
def models():
 for x in range(1,8):
  states=[i for i in range(8) if i|x==x]
  for r in range(8):
   if any(r>>j&1 and (1<<a|1<<b)|x!=x for j,(a,b) in enumerate(edges)): continue
   seen=x&-x
   for _ in range(3):
    for j,(a,b) in enumerate(edges):
     pair=1<<a|1<<b
     if r>>j&1 and seen&pair:seen|=pair
   connected=seen==x
   for k in range(1,1<<len(states)):
    f=u=0
    for j,a in enumerate(states):
     if k>>j&1:f|=1<<a;u|=a
    if u:yield x,r,f,u,connected
rows=list(models())
with (Path(__file__).parent/'minimum.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('connected_required coverage models RF XF XR XRF pointed'.split())
 for conn,full in itertools.product((False,True),repeat=2): # 
  m=[(x,r,f) for x,r,f,u,c in rows if (not conn or c) and (not full or x==u)]
  counts=[len({tuple(z[i] for i in indices) for z in m}) for indices in [(1,2),(0,2),(0,1),(0,1,2)]]
  assert (counts[0]==len(m))==(conn or full) and max(counts[1:3])<len(m)
  print(conn,full,len(m),counts);w.writerow([int(conn),'full' if full else 'nonempty',len(m),*counts,sum(f.bit_count() for x,r,f in m)])
