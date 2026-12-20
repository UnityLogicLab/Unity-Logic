from math import log2,sqrt
from collections import Counter
from itertools import combinations
import csv
def h(seq):
 c=Counter(seq); n=c.total()
 return -sum(v/n*log2(v/n) for v in c.values())
with open('Bits.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['n','ensemble','states','H','C','pair_sum','C_recode'])
 for n in range(3,13):
  allx=list(range(2**n))
  for label,x in [('free',allx),('even',[v for v in allx if v.bit_count()%2==0]),('copies',[0,2**n-1])]:
   col=[[v>>i & 1 for v in x] for i in range(n)]
   y=[v>>1 | (v.bit_count()%2)<<(n-1) for v in x]
   assert len(set(y))==len(x)
   w.writerow([n,label,len(x),h(x),sum(map(h,col))-h(x),sum(h(a)+h(b)-h(zip(a,b)) for a,b in combinations(col,2)),sum(h(v>>i&1 for v in y) for i in range(n))-h(y)])
# x=r/b; acceleration unit GM/b^2, eta=a0/(6 GM/b^2)
with open('Gravity.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['eta','x','baryon_fraction','gB','extra_point','extra_extended','total','halo_fraction_of_M','halo_total'])
 for eta in [.1,1,10]:
  for x in [.01,.03,.1,.3,.5,1,2,3,5,10,30,100]:
   m=x**3/(1+x*x)**1.5; g=m/x**2; p=sqrt(eta*g); d=p*sqrt(1+3/(1+x*x))
   halo=x*x*d
   w.writerow([eta,x,m,g,p,d,g+d,halo,(m+halo)/x**2])
