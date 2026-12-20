from itertools import combinations as comb,combinations_with_replacement as teams
import csv
U='ABCDEF'
def run(w,n,k):
 jobs=[(a+b,i*j) for (a,i),(b,j) in comb(zip(U,w),2)]
 def full(t):return set(''.join(t))
 def coverage(t):
  u=full(t)
  return sum(x for pair,x in jobs if set(pair)<=u)
 def peak(t):
  loads=[]
  for m in range(1,len(t)+1):
   for sub in comb(range(len(t)),m):
    forced=full(t)-set(''.join(s for i,s in enumerate(t) if i not in sub))
    y=sum(x*len(set(pair)&forced) for pair,x in jobs if set(pair)<=full(t))
    loads.append((y+m-1)//m)
  return max(loads)
 for t in teams([''.join(z) for z in comb(U,k)],n):
  f=coverage(t);out=[t[:j]+t[j+1:] for j in range(n)]
  r=min(map(coverage,out))
  yield (' '.join(t),f,r,peak(t) if f==sum(x for _,x in jobs) else -1,max(map(peak,out)) if r==sum(x for _,x in jobs) else -1)
if __name__=='__main__':
 for name,w in [('mixed',[5,4,3,2,1,1]),('equal',[1]*6)]:
  T=sum(i*j for i,j in comb(w,2))
  for n,k in [(2,3),(3,2),(3,4),(4,3)]:
   rows=list(run(w,n,k))
   with open(f'{name}_{n}x{k}.csv','w') as f:
    c=csv.writer(f);c.writerow(['team','F','R','peak','peak_after']);c.writerows(rows)
   a=[x for x in rows if x[1]==T];best=max(y[2] for y in a);b=[x for x in a if x[2]==best]
   print(name,n,k,len(rows),len(a),len(b),min(b,key=lambda x:(x[4],x[3])),min(a,key=lambda x:x[3]),max(x[4] for x in b),flush=True)
