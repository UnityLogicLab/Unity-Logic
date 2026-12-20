import csv,math,pathlib
def rows(name):
 with pathlib.Path(__file__).with_name(name).open() as f:return list(csv.reader(f))[1:]
r=rows('Results.csv')
assert len(set(tuple(x[:3]) for x in r))==len(r)==50
for row in r:
 n,y,t,b,p,q=map(float,row)
 def survive(E,T):
  return math.exp(-n*y*31557600/(1e-9*math.exp(E/(8.617333262145e-5*T))))
 assert abs(survive(b,t)-.99)<1e-12
 assert abs(survive(b*300/t,t)+p-1)<1e-11
 assert abs(survive(1.5,t)+q-1)<1e-11
s=rows('Refresh.csv')
assert len(s)==3
for row in s:
 y,p,q,risk=map(float,row)
 m=100/y
 assert abs((1-p)**m-.99)<1e-12 and abs(q-.01)<1e-12
 assert abs(((1-p)*(1-math.log(1-p)))**m+risk-1)<1e-12
print('PASS UE-058')
