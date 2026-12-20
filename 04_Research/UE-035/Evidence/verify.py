from model import *
rows=list(csv.DictReader(open('envelope.csv')))
checks=0
with open('stress.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['A','B','intact','one_random_out','link_out','p90_q90','only_A','only_B','worst_single_failure'])
 for prof in profiles:
  W=weights(prof);T=sum(W)
  data=[]
  for A,B in cases:
   scores={}
   for a,b,k in product(range(2),repeat=3):
    u=set(A) if a else set();v=set(B) if b else set()
    scores[a,b,k]=sum(w for t,w in zip(tasks,W) if set(t)<=u or set(t)<=v or (k and set(t)<=u|v))
   M=masses(A,B,prof)
   if prof=='mixed':
    x,y=line(M,F(9,10))
    out.writerow([A,B,F(scores[1,1,1],T),F(scores[1,0,0]+scores[0,1,0],2*T),F(scores[1,1,0],T),x+y*F(9,10),F(scores[1,0,0],T),F(scores[0,1,0],T),F(min(scores[1,0,0],scores[0,1,0]),T)])
   data.append((scores,M))
  for i in [7,9,10]:
   p=F(i,10);lines=[line(M,p) for scores,M in data]
   env=[r for r in rows if r['profile']==prof and F(r['p'])==p]
   for j in range(101):
    q=F(j,100);mx=-1
    probs={(a,b,k):(i if a else 10-i)*(i if b else 10-i)*(j if k else 100-j) for a,b,k in product(range(2),repeat=3)}
    for (scores,M),(x,y) in zip(data,lines):
     v=F(sum(s*probs[t] for t,s in scores.items()),T*10000)
     assert v==x+y*q
     mx=max(mx,v);checks+=1
    vals=[F(r['base'])+F(r['slope'])*q for r in env if F(r['from_q'])<=q<=F(r['through_q'])]
    assert vals and all(u==mx for u in vals)
print('OK',checks,'scores;',3*3*101,'optima')
