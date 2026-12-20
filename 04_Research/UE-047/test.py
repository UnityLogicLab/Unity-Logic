from fractions import Fraction as F
from itertools import product
import csv
def trace(q):
    out={}
    for x,m,b,g in product(range(2), repeat=4):
        y=x if m or b else g
        k=x,m,y
        out[k]=out.get(k,0)+(q if b else 1-q)/8
    return out
def access(q):
    return {(x,m,y):(F(x==y) if m else q*(x==y)+(1-q)/2)/4 for x,m,y in product(range(2),repeat=3)}
def gap(a,b):
    return max(abs(a[k]-b[k]) for k in a)
with open('Results.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['q','x','m','y','trace','access'])
    for i in range(101):
        q=F(i,100)
        a,b=trace(q),access(q)
        assert sum(a.values())==sum(b.values())==1 and gap(a,b)==0
        for k in sorted(a): w.writerow([q,*k,a[k],b[k]])
assert gap(trace(F(3,5)),access(F(1,2)))==F(1,80)
print('808 checks OK. Control 1/80')
