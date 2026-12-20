from itertools import combinations, product, permutations
from functools import lru_cache
from collections import Counter
import csv
E=list(combinations(range(5),2))
X=list(product((-1,1),repeat=5))
@lru_cache(None)
def step(s,learn):
 x,w=s
 a=[0]*5
 for (i,j),v in zip(E,w):
  a[i]+=v*x[j];a[j]+=v*x[i]
 y=tuple(1 if h>0 else -1 if h<0 else z for h,z in zip(a,x))
 if learn:w=tuple(max(-2,min(2,v+(x[i]*y[j]+x[j]*y[i])//2)) for (i,j),v in zip(E,w))
 return y,w
@lru_cache(None)
def orbit(s,L):
 seen={};path=[]
 while s not in seen:
  seen[s]=len(path);path.append(s);s=step(s,L)
 return tuple(path[seen[s]:]),seen[s]
def flip(s,i):return tuple(-v if i==j else v for j,v in enumerate(s[0])),s[1]
@lru_cache(None)
def robust(C,L):
 return all(step(flip(s,i),L)[0]==step(s,L)[0] for s in C for i in range(5))
def main():
 for L in (False,True):
  c=Counter();at=set()
  for w in product((-1,1),repeat=10):
   for x in X:
    C,t=orbit((x,w),L);at.add(min(C))
    c[len(C),robust(C,L),len(set(C[0][0]))==1]+=1
  print(L,c,len(at))
if __name__=='__main__':main()
