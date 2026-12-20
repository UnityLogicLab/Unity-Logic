exec(open('experiment.py').read().split('rows=[')[0])
n=32
rng=np.random.default_rng(151)
patterns=np.array([rng.permutation([1.,-1.]*16) for _ in range(50)])
w=.55+.15*np.vstack([patterns,np.array([rng.permutation(r) for r in patterns])])
x=np.full_like(w,.1)
out=[]
for i in range(14001):
 if i%10==0:out.append(x.copy())
 def f(x,w):
  u=sum(np.roll(x*w,j,1) for j in [-2,-1,1,2])/4
  return (1-x)*(.04+20*u*u)-x,.02*(1-w-4*x*w)
 a,b=f(x,w);a,b=f(x+.025*a,w+.025*b);x,w=x+.05*a,w+.05*b
res=[['id','shuffle','rise','time','projection','sd']]
for j,v in enumerate(np.array(out).transpose(1,0,2)):
 y=v.mean(1)
 for k,i in enumerate(np.where((y[:-1]<.5)&(y[1:]>=.5))[0][:10]):
  z=v[i]+(.5-y[i])/(y[i+1]-y[i])*(v[i+1]-v[i])
  res.append([j%50,j//50,k+1,i*.5,z@patterns[j%50]/32,z.std()])
save('memory',res)
for k in [1,2,5,10]:
 for s in [0,1]:
  a=np.array([r[4:] for r in res[1:] if r[1]==s and r[2]==k]);print(k,s,len(a),np.abs(a).mean(0))
