import csv,math
def rows(f):
 with open(f+'.csv') as fp:return list(csv.reader(fp))[1:]
b=rows('Bits');g=rows('Gravity')
assert len(b)==len(set(tuple(r[:2]) for r in b))==30
for n,l,*r in b:
 n=int(n)
 assert list(map(float,r))=={'free':[2**n,n,0,0,0],'even':[2**(n-1),n-1,1,0,0],'copies':[2,1,n-1,n*(n-1)//2,n-1-(n%2==0)]}[l]
assert len(g)==len(set(tuple(r[:2]) for r in g))==36
def F(t):return t*(t/math.hypot(1,t))**3
last={}
for row in g:
 a,x,m,v,p,d,t,h,u=map(float,row)
 step=x*1e-5
 deriv=(F(x+step)-F(x-step))/(2*step)
 for got,want in [(m,F(x)/x),(v,m/x**2),(p,math.sqrt(a*v)),(d,math.sqrt(a*deriv)/x),(t,v+d),(u,t),(h,d*x*x)]:
  assert math.isclose(got,want,rel_tol=2e-8)
 assert h>last.get(a,0); last[a]=h
print('PASS UE-060',len(b),len(g))
