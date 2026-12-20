"""Python >=3.9, standard library only. All comparisons use exact fractions."""
from fractions import Fraction as F
from itertools import product,combinations
from collections import defaultdict
import csv,sys,math
from pathlib import Path
from functools import reduce
OUT=Path(__file__).resolve().parent
I=range(3); E=list(combinations(I,2))
def measure(w):
 x,y,z,u,v,s=w
 A=((u,x,y),(x,v,z),(y,z,s))
 b=tuple(map(sum,A)); Z=sum(b)
 B=tuple(F(q,Z)for q in b)
 P=tuple(tuple(F(a,h) for a in row)for row,h in zip(A,b))
 D=tuple(sum(abs(a-c) for a,c in zip(P[i],P[j]))/2 for i,j in E)
 R=tuple(int(q>0)for q in w)
 P2=[[sum(P[i][k]*P[k][j]for k in I)for j in I] for i in I]
 T=sum(B[i]*P2[i][j]*P[j][i] for i in I for j in I)
 # independent expression by enumerating closed walks in integer weights
 Z2=math.prod(b)
 Q=sum(A[i][j]*A[j][k]*A[k][i]*(Z2//b[j])*(Z2//b[k])for i,j,k in product(I,repeat=3))
 assert T==F(Q,Z*Z2**2)
 return B,D,R,T
def generic(w):
 x,y,z,u,v,s=w
 b=(u+x+y,v+x+z,s+y+z)
 return len(set(b))==3 and all(b[i]**2!=b[j]*b[k] for i,j,k in ((0,1,2),(1,0,2),(2,0,1)))
def worlds(m):
 for w in product(range(m+1),repeat=6):
  if sum(q>0 for q in w[:3])>=2 and reduce(math.gcd,w)==1:yield w
def fmt(t):return ' '.join(map(str,t))
def run(m):
 data={w:measure(w)for w in worlds(m)}
 with open(OUT/f'worlds_{m}.csv','w',newline='')as f:
  o=csv.writer(f);o.writerow(['w12 w13 w23 w11 w22 w33','B','D12 D13 D23','R','T3','sparse','generic'])
  for w,(B,D,R,T)in data.items():o.writerow([fmt(w),fmt(B),fmt(D),fmt(R),T,int(sum(R)<=4),int(generic(w))])
 rows=[];cases=[]
 for label,sparse,gen in [('core',1,1),('sparse',1,0),('dense_allowed',0,1),('all',0,0)]:
  ds={w:q for w,q in data.items()if (not sparse or sum(q[2])<=4)and(not gen or generic(w))}
  for view in ['BDR','DR','BR','BD']:
   g=defaultdict(list)
   for w,q in ds.items():g[tuple(q['BDR'.index(c)]for c in view)].append(w)
   amb=[l for l in g.values() if len({ds[w][3]for w in l})>1]
   rows.append([m,label,view,len(ds),len(g),len(amb),sum(map(len,amb)),sum(len(l)>1 for l in g.values())])
   if label=='core' and view=='BDR':assert len(ds)==len(g)
   if amb:
    def endpoints(l):
     k=lambda w:ds[w][-1]
     return min(l,key=k),max(l,key=k)
    def score(pair):
     a,b=pair
     return (max(a+b),-(ds[b][3]-ds[a][3]),sum(a+b))
    a,b=min(map(endpoints,amb),key=score)
    for w in (a,b):
     B,D,R,T=ds[w];cases.append([m,label,view,fmt(w),fmt(B),fmt(D),fmt(R),T])
 return rows,cases
if __name__=='__main__':
 rows=[];pairs=[]
 for m in (2,3,4):
  rr,pp=run(m);rows+=rr;pairs+=pp
 for name,header,values in [('summary','max class view worlds groups ambiguous_T3 affected_worlds ambiguous_matrix',rows),('pairs','max class view weights B D R T3',pairs)]:
  with open(OUT/(name+'.csv'),'w',newline='')as f:
   o=csv.writer(f);o.writerow(header.split());o.writerows(values)
 a,b=(8,0,6,20,0,1),(12,0,2,16,0,5)
 p,q=measure(a),measure(b)
 assert p[:3]==q[:3] and p[3]!=q[3]
 print('exception:',p,q)
