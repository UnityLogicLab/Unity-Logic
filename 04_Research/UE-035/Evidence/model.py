from itertools import combinations,combinations_with_replacement,product
from fractions import Fraction as F
from collections import Counter
import csv
skills='ABCDEF'
tasks=[''.join(t) for t in combinations(skills,2)]
groups=[''.join(t) for t in combinations(skills,3)]
cases=list(combinations_with_replacement(groups,2))
profiles={'equal':[1]*6,'mixed':[5,4,3,2,1,1],'core':[1,1,1,0,0,0]}
def weights(prof):
 return [a*b for a,b in combinations(profiles[prof],2)]
def classes(A,B):
 a,b=set(A),set(B)
 return [int(set(t)<=a)+int(set(t)<=b) if set(t)<=a|b else -1 for t in tasks]
def masses(A,B,prof):
 u=classes(A,B);W=weights(prof)
 return tuple(F(sum(v for i,v in zip(u,W) if i==j),sum(W)) for j in (-1,0,1,2))
def line(M,p):
 z,c,s,b=M
 return (p*s+(2*p-p*p)*b,p*p*c)
def best(lines,q):
 return max(v+w*q for v,w in lines)
if __name__=='__main__':
 with open('allocations.csv','w',newline='') as f,open('envelope.csv','w',newline='') as g:
  out=csv.writer(f);out.writerow(['profile','A','B','distinct_per_side','missing','joint','single','both','base','slope','q0','q0.3','q0.5','q0.9','q1'])
  env=csv.writer(g);env.writerow(['profile','p','from_q','through_q','base','slope','example_a','example_b','ties_interior'])
  for prof in profiles:
   for p in [F(9,10),F(7,10),F(1)]:
    choices={}
    for A,B in cases:
     M=masses(A,B,prof);v,w=line(M,p)
     choices.setdefault((v,w),[]).append((A,B))
     if p==F(9,10):out.writerow([prof,A,B,len(set(A)-set(B)),*M,v,w,*[v+w*q/10 for q in (0,3,5,9,10)]])
    for v,w in choices:
     lo,hi=F(0),F(1)
     for V,W in choices:
      if W<w:lo=max(lo,(V-v)/(w-W))
      elif W>w:hi=min(hi,(v-V)/(W-w))
      elif V>v:hi=-1
     if lo<hi:
      a,b=choices[v,w][0]
      env.writerow([prof,p,lo,hi,v,w,a,b,len(choices[v,w])]);print(prof,p,lo,hi,v,w,a,b,len(choices[v,w]))
 for a,b in [('ABC','ABC'),('ABC','ABD'),('ABC','ADE'),('ABC','DEF'),('ADF','BCE'),('ACE','BDF')]:
  print(a,b,[str(x) for x in masses(a,b,'mixed')])
