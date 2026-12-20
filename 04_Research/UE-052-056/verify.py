import csv,itertools as it,math
def rows(n):
 with open(f'studies/UE-0{n}/Results.csv') as f:return list(csv.reader(f))[1:]
def check(v):
 if not v:raise ValueError
a=rows(52)
check(len(set((x,y) for x,y,k in a))==len(a)==256)
for x,y,k in a:check(bin(int(x,2)^int(y,2)).count('1')==int(k))
b=rows(53)
for m in range(1,6):
 group=[r for r in b if int(r[0])==m]
 check(len(group)==len(set(r[1] for r in group))==m**4)
 check(sum(int(r[2]) for r in group)==math.perm(m,4))
 for _,f,e,p in group:
  check(int(p)==any([d[int(x)] for x in f]==[0,1,0,1] for d in it.product(range(2),repeat=m)))
c=rows(54)
check(len(c)==8 and len({r[-1] for r in c})==4)
for i,(h,n,f,p,m) in enumerate(c):check(h==format(i,'03b') and p==str(int(i>=2)) and m==n+p and n==h[-1] and f=='0|1')
d=rows(55)
check(len(d)==len(set(tuple(r[:3]) for r in d))==343)
for row in d:
 g=list(map(int,row[:3]));v=[1,0,0]
 for _ in range(3):v=[sum(v[i] for i,x in enumerate(g) if x&(1<<j)) for j in range(3)]
 check([sum(v),sum(x>0 for x in v)]==list(map(int,row[3:])))
e=rows(56)
check([list(map(int,r)) for r in e]==[[n,2**n,2,n+1,2] for n in range(1,9)])
print('PASS 052-056')
