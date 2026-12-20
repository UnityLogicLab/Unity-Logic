"""UE-019. Python 3.10+ standard library. Run in a writable folder."""
from pathlib import Path
from itertools import combinations, permutations
import csv, math
out=Path(__file__).resolve().parent
def write(name,fields,rows):
 with (out/name).open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def maps(n):
 for p in permutations(range(n)):
  yield tuple(sum(1<<p[i] for i in range(n) if s>>i&1)for s in range(1<<n))
def graphs(n):
 edges=list(combinations(range(n),2))
 E=[(1<<i)|(1<<j) for i,j in edges]
 allp=list(maps(n))
 actions=[[1<<E.index(p[e]) for e in E]for p in allp]
 seen=set()
 for m in range(1<<len(E)):
  if m in seen:continue
  bits=[i for i in range(len(E))if m>>i&1]
  aut=[];orb=set()
  for p,a in zip(allp,actions):
   dest=sum(a[i]for i in bits);orb.add(dest)
   if m==dest:aut.append(p)
  seen.update(orb)
  assert len(orb)*len(aut)==math.factorial(n)
  ed=[E[i] for i in bits]
  yield m,ed,aut,len(orb)
def components(n,ed):
 v=1
 for _ in range(n):
  for e in ed:
   if e&v:v|=e
 return v==(1<<n)-1
def point_orbits(n,aut):
 return {tuple(sorted({p[1<<i] for p in aut})) for i in range(n)}
def stable_masks(n,aut):
 return [m for m in range(1,1<<n)if all(p[m]==m for p in aut)]
def orbit_masks(items,aut):
 return sorted({sum(1<<x for x in {p[m]for p in aut})for m in items})
def families(n,aut):
 # invariant families are precisely unions of whole orbits of modes
 fam=[0]
 for mask in orbit_masks(range(1<<n),aut):
  fam.extend([x|mask for x in fam])
 return fam[1:]
def stats(n,fs):
 full=(1<<n)-1
 pairs=[(1<<x)|(1<<y)for x,y in combinations(range(n),2)]
 data=[0]*8
 for f in fs:
  modes=[s for s in range(1<<n) if f>>s&1]
  cov=0
  for s in modes:cov|=s
  allp=cov==full;whole=full in modes
  pair=allp and all(any(m&p==p for m in modes)for p in pairs)
  merge=all((a|b)in modes for a,b in combinations(modes,2))
  assert not (merge and allp and not whole)
  for j,b in enumerate((True,cov!=0,allp,whole,pair,pair and not whole,allp and not whole,merge and allp)):
   data[j]+=int(b)
 return data
if __name__=='__main__':
 gs=[];fs=[];counts=[];simple=[]
 for n in range(1,7):
  group=list(graphs(n));start=len(gs)
  for m,ed,aut,weight in group:
   stable=stable_masks(n,aut);k=len(point_orbits(n,aut))
   assert len(stable)==2**k-1
   connect=components(n,ed)
   gs.append([n,m,weight,int(connect),len(aut),k,len(stable),len(stable)-1,' '.join(map(str,stable))])
   if n<=4:
    families_list=families(n,aut);a=stats(n,families_list)
    assert (a[1]==a[2])==(k==1)
    fs.append([n,m]+a)
  local=gs[start:]
  counts.append([n,len(local),sum(q[3]for q in local),sum(q[5]==1 for q in local),sum(q[3] and q[5]==1 for q in local),sum(q[3] and q[5]>1 for q in local),sum(q[2]for q in local)])
  if n<=4:simple.append([n]+stats(n,range(1,1<<(1<<n))))
 write('graphs.csv','n graph labelled_copies connected automorphisms point_orbits invariant_nonempty_P invariant_partial_P P_masks',gs)
 write('summary.csv','n classes connected transitive connected_transitive connected_nontransitive labelled',counts)
 labels='families nonempty_P full_P full_mode pair_cover pair_no_full_mode full_P_no_full_mode merge_full_P'
 write('invariant.csv','n graph '+labels,fs);write('modes.csv','n '+labels,simple)
 print('classes',counts);print('all families',simple)
 print('invariant totals by graph class', [sum(t[i]for t in fs)for i in range(2,10)])
