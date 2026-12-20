from work import *
with open('links.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['type','kept','tests','returned','new_stable','lost','five_return_num','five_return_den'])
 for k in (1,-1):
  s=((1,)*5,(2*k,)*10)
  for m in range(5):
   A=Counter()
   for b in product((-1,1),repeat=5-m):
    t=((b[0],1,1,1,1),(2*k,)*m+b[1:]+(2*k,)*6)
    u=go(t,True,6)
    if u==s:A['same']+=1
    elif resistant(orbit(u,True)[0],True) and go(u,True,2)==u:A['other']+=1
    else:A['out']+=1
   q=sum(A.values());a=A['same']
   print(k,m,q,A,(a/q)**5)
   out.writerow([k,m,q,a,A['other'],A['out'],a**5,q**5])
