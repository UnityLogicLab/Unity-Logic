"""UE-025A. All binary predicates and all subsets of the five profiles."""
from itertools import combinations,product
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
def save(name,header,rows):
 with (root/name).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def le(x,y):return all(a<=b for a,b in zip(x,y))
def tests(X,q=2):
 return [p for p in product(range(q),repeat=len(X)) if all(p[i]<=p[j] for i,x in enumerate(X)for j,y in enumerate(X)if le(x,y))]
def faithful(X,A):
 return all(le(x,y)==all(p[i]<=p[j]for p in A)for i,x in enumerate(X)for j,y in enumerate(X))
def minimal(X,P):
 for k in range(len(P)+1):
  L=[T for T in combinations(P,k) if faithful(X,T)]
  if L:return k,L
def tag(x):return ''.join(map(str,x))
def encode(T):return ' '.join(map(tag,T))
X=('000','100','110','101','111')
P=tests(X)
pred=list(product(range(2),repeat=5))
results=[]
for T in combinations(pred,3):
 inject=len(set(zip(*T)))==5
 mono=all(p in P for p in T)
 keep=faithful(X,T)
 results.append((encode(T),int(inject),int(mono),int(keep)))
save('triples.csv','predicates injective monotone exact',results)
print('all, injective, monotone, both, exact',len(results),sum(t[1] for t in results),sum(t[2]for t in results),sum(t[1]*t[2]for t in results),sum(t[3]for t in results))
print('tests',encode(P))
full=[]
for k in range(len(P)+1):
 for T in combinations(P,k):
  if faithful(X,T):full.append((k,encode(T)))
save('exact.csv','size tests',full)
print('faithful sets',len(full),full[:1])
cases=[]
for k in range(1,6):
 for Y in combinations(X,k):
  m,L=minimal(Y,tests(Y))
  cases.append([encode(Y),m,len(L),encode(L[0])])
save('subsets.csv','profiles minimum solutions example',cases)
print(*cases[-6:],sep='\n')
Q=tests(X,3);m,L=minimal(X,Q)
print('ternary',len(Q),m,len(L))
save('graded.csv','test1 test2',[[tag(a),tag(b)]for a,b in L])
Y=tuple(x+'0' for x in X)+('1111',)
m,L=minimal(Y,tests(Y))
print('extension',m,len(L),encode(L[0]))
