import numpy as np, csv
from scipy.signal import find_peaks
import matplotlib.pyplot as plt
def save(name,rows):
 with open(name+'.csv','w',newline='') as f: csv.writer(f).writerows(rows)
def run(n,cases,dt=.05,T=1200,init=None):
 g,k,e,p,seed=np.array(cases).T
 g,k,e,p=[a[:,None] for a in (g,k,e,p)]
 if init is None:
  z=np.array([np.random.default_rng(int(s)).uniform(.05,.95,(2,n)) for s in seed])
  x,w=z[:,0],z[:,1]
 else:x,w=init
 def rhs(x,w):
  u=x*w
  if n>1:u=(np.roll(u,1,1)+np.roll(u,-1,1)+np.roll(u,2,1)+np.roll(u,-2,1))/4
  return (1-x)*(.04+g*u**p)-x,e*(1-w-k*x*w)
 out=[]
 for i in range(round(T/dt)):
  if i%round(.5/dt)==0:out.append([x.mean(1),w.mean(1),x.std(1),w.std(1)])
  a,b=rhs(x,w);a,b=rhs(x+.5*dt*a,w+.5*dt*b)
  x,w=x+dt*a,w+dt*b
 return np.array(out).transpose(2,1,0)
def stats(v):
 x=v[0,len(v[0])//2:]
 j=find_peaks(x,prominence=.1)[0]
 d=np.diff(j)*.5
 amp=np.ptp(x);cv=d.std()/d.mean() if len(d)>0 else 99
 return [int(len(j)>=5 and cv<.05 and np.ptp(x[len(x)//2:])>.2),amp,len(j),np.mean(d) if len(d) else 0,cv,v[2,-200:].mean(),v[3,-200:].mean()]
rows=[['N','dt','gain','fatigue','rate','power','seed','cycle','range','peaks','period','CV','sdX','sdW']]
grid=[(g,k,.02,2,1) for k in [1,2,4,8,12,16,24,32] for g in [6,10,15,20,30,40,60,80]]
base=(20,4,.02,2)
for n,dt,c in [(1,.05,grid),(32,.05,[(*a,s) for a in [base,(20,4,0,2),(20,0,.02,2),(20,4,.02,1),(20,4,.2,2),(20,4,1,2)] for s in range(10)]),(64,.025,[(*base,s) for s in range(5)]),(32,.025,[(*base,0)])]:
 v=run(n,c,dt)
 for case,z in zip(c,v):rows.append([n,dt,*case,*stats(z)])
 if n==32 and dt==.05:
  t=np.arange(2400)*.5
  save('trace',[['time','activity','strength','sdX','sdW','fixed']]+list(zip(t,*v[0],v[10,0])))
  fig,ax=plt.subplots(2,1,figsize=(10,5.6),layout='constrained')
  for y,name,col in [(v[0,0],'Активность','#146484'),(v[0,1],'Сила связей','#c07921'),(v[10,0],'Активность при постоянных связях','#848b93')]:
   ax[0].plot(t,y,label=name,color=col)
  ax[0].set(xlim=(800,1100),ylim=(0,1.12));ax[0].legend(ncol=3,fontsize=9,loc='upper center')
  ax[1].plot(t,v[0,2],color='#146484');ax[1].set(xlim=(0,300),xlabel='Время модели',ylabel='Разброс активности')
  for a in ax:a.spines[['top','right']].set_visible(False);a.grid(alpha=.15)
  fig.savefig('cycles.png',dpi=150)
save('runs',rows)
# Homogeneous restart, same activity, different stored strength
z=run(1,[(*base,0)]*2,T=200,init=(np.full((2,1),.1),np.array([[.35],[.65]])))
save('restart',[['time','weak','strong']]+list(zip(np.arange(400)*.5,*z[:,0])))
# all elementary cellular automata, ring length 12, exact state recurrence
ca=[['rule','seed','transient','period','density_range']]
for rule in range(256):
 for seed in range(10):
  m=int(np.random.default_rng(seed).integers(4096));seen={};a=[]
  while m not in seen:
   seen[m]=len(a);a.append(m.bit_count()/12)
   b=m|(m<<12);m=sum(((rule>>((b>>((i-1)%12))&7))&1)<<i for i in range(12))
  ca.append([rule,seed,seen[m],len(a)-seen[m],np.ptp(a[seen[m]:])])
save('automata',ca)
