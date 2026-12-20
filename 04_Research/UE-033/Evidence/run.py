from work import *
def code(v):return ''.join('+' if x==1 else '-' for x in v)
counter=Counter()
with open('starts.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['x','w','period0','time0','robust0','period1','time1','robust1','target1'])
 basins=Counter()
 for w in product((-1,1),repeat=10):
  for x in X:
   row=[code(x),code(w)]; flags=[]
   for L in (False,True):
    C,t=orbit((x,w),L);ok=resistant(C,L)
    row.extend((len(C),t,int(ok)));flags.append(ok)
    counter[L,len(C),ok]+=1
   counter[tuple(flags)]+=1
   if ok:
    s=C[0];z,v=s;k=1 if len(C)==1 else -1
    assert v==tuple(2*k*z[i]*z[j] for i,j in E)
    assert C[-1][0]==tuple(k*b for b in z)
    basins[k,z]+=1
   out.writerow(row+[code(C[0][0]) if ok else ''])
print(counter);print('basins',Counter((k,a) for (k,z),a in basins.items()))
with open('replace.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['k','t','single','single_phases','full_staged','out_of','simultaneous','out_of_all'])
 for k in (1,-1):
  s=((1,)*5,(2*k,)*10)
  for t in (2,4,6,8,12):
   hit=sum(go(reset(s,0,r),True,t)==s for r in X)
   same=sum(go(reset(s,0,r),True,t)[0]==s[0] for r in X)
   total=sum(go((x,w),True,t)==s for w in product((-1,1),repeat=10) for x in X)
   out.writerow([k,t,hit,same,hit**5,32**5,total,32768])
   print(k,t,hit,same,(hit/32)**5,total,total/32768)
