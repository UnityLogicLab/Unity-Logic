from sim import *
@lru_cache(None)
def go(s,L,t):
 for _ in range(t):s=step(s,L)
 return s
@lru_cache(None)
def resistant(C,L):
 return all(go(flip(s,i),L,4)==go(s,L,4) for s in C for i in range(5))
def reset(s,i,r):
 x,w=s
 z=iter(r[1:])
 return (tuple(r[0] if i==j else v for j,v in enumerate(x)),tuple(next(z) if i in e else v for v,e in zip(w,E)))
if __name__=='__main__':
 for L in (False,True):
  c=Counter();valid=Counter()
  for w in product((-1,1),repeat=10):
   for x in X:
    C,t=orbit((x,w),L)
    c[len(C),resistant(C,L)]+=1
    if resistant(C,L):valid[C[0]]+=1
  print(L,c,len(valid))
  print(Counter((len(orbit(s,L)[0]),sum(go(reset(s,0,r),L,6)==s for r in X)) for s in valid))
