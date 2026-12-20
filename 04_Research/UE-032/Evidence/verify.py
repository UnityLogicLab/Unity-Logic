import itertools as it,csv
from collections import Counter
D=(0,1,2,3,3,2,1,0)
P=((1,2,3,0),(1,0,2,3))
def parents(g,b):
 return {j for j in (1,2,4) if any((g[x]^g[x^j])&b for x in range(8))}
def strong(gs):
 edges={(j,b) for g in gs for b in (1,2,4) for j in parents(g,b)}
 for i in (1,2,4):
  s={i}
  for _ in range(2):s|={b for j,b in edges if j in s}
  if len(s)<3:return False
 return True
def exact(p):
 for choose in it.product((0,1),repeat=8):
  f=tuple(p[D[x]]^(7*choose[x]) for x in range(8))
  if all(len(parents(f,b))<=2 for b in (1,2,4)):yield f
R=list(csv.DictReader(open('rules.csv')))
rules={(tuple(map(int,r['A'])),tuple(map(int,r['B']))) for r in R}
assert rules==set(it.product(*map(exact,P)))
n=0
for r in R:
 gs=[tuple(map(int,r[c])) for c in 'AB']
 assert strong(gs)==bool(int(r['joint']))
 assert all(strong([g]) for g in gs)==bool(int(r['each']))
 for x,b in it.product(range(8),(1,2,4)):
  y=x^b
  def signature(z):return (D[z]==0,D[gs[0][z]]==0,D[gs[1][z]]==0)
  assert signature(x)!=signature(y)
  for g in gs:assert D[g[x]]!=D[g[y]]
  n+=1
print('pairs',len(rules),'single perturbations distinct',n)
print([r for r in R if r['each']=='1'])
