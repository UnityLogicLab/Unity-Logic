"""Constructive inverse, verification without labels and a check by path propagation."""
from experiment import *
from itertools import permutations
def recover(B,D,R):
 A=[[None]*3 for _ in I]
 def put(i,j,v):A[i][j]=A[j][i]=v
 def dist(i,j):return D[E.index(tuple(sorted((i,j))))]
 def finish():
  for i in I:
   put(i,i,B[i]-sum(A[i][j]for j in I if i!=j))
  return tuple(A[i][j]for i,j in E)+tuple(A[i][i]for i in I)
 if sum(R[:3])==3:
  l=next((i for i in I if R[3+i]),0)
  i,j=[k for k in I if k!=l]
  z=dist(i,j)*min(B[i],B[j]);put(i,j,z);put(i,l,B[i]-z);put(j,l,B[j]-z)
  return finish()
 i,j=E[R[:3].index(0)];m=3-i-j;put(i,j,F(0))
 if not R[i+3] or not R[j+3]:
  if R[i+3]:i,j=j,i
  put(i,m,B[i]);put(j,m,B[j]*(1-dist(i,j)))
  return finish()
 a,h,c=B[i],B[m],B[j];s=1-dist(i,j)
 options=set()
 for x in (a*s,h-c*s):
  y=h-x
  if 0<x<a and 0<y<c and min(x/a,y/c)==s and min(x/h,1-x/a)==1-dist(i,m) and min(y/h,1-y/c)==1-dist(j,m):options.add(x)
 assert len(options)==1
 x=options.pop();put(i,m,x);put(j,m,h-x);return finish()
def perm(w,p):
 return tuple(w[E.index(tuple(sorted((p[i],p[j]))))]for i,j in E)+tuple(w[3+i]for i in p)
def propagate(w,b):
 x,y,z,u,v,s=w
 out=0
 for start in I:
  q=[F(i==start)for i in I]
  for step in I:
   a,d,c=q[0]/(x+y+u),q[1]/(x+z+v),q[2]/(y+z+s)
   q=[a*u+d*x+c*y,a*x+d*v+c*z,a*y+d*z+c*s]
  out+=b[start]*q[start]
 return out
if __name__=='__main__':
 cases=[w for w in worlds(4)if generic(w)and sum(x>0 for x in w)<=4]
 assert len(cases)==2322
 views=['BDR','DR','BR','BD'];g={v:defaultdict(set) for v in views}
 count=0
 for w in cases:
  b,d,r,t=measure(w)
  Z=sum(w)+sum(w[:3])
  assert recover(b,d,r)==tuple(F(u,Z)for u in w)
  assert t==propagate(w,b)
  variants=[perm(w,p)for p in permutations(I)]
  if w!=min(variants):continue
  count+=1
  vs=[measure(w2)for w2 in variants]
  assert all(v[3]==t for v in vs)
  for view in views:
   key=min(tuple(v['BDR'.index(k)]for k in view)for v in vs)
   g[view][key].add(t)
 print('Recovered and propagated:',len(cases),'Distinct up to permutation:',count)
 assert count==387
 for view,dic in g.items():
  print(view,len(dic),sum(len(s)>1 for s in dic.values()))
