import pandas as pd,numpy as np,matplotlib.pyplot as plt
from simulate import advance
d=pd.read_csv('branches.csv')
q=d[d.persistent & (d.fixed_R<.9)&(d.blind_R<.9)&(d.rest_R<.9)].iloc[0]
print(q)
s=q.seed;g=list(map(int,q.nodes.split('-')))
z=np.load('sim0.32_0.1.npz')
A=z['A'][s,:,0][:,g][:,:,g];t=z['t'][s,:,0][:,g];w=z['w'][s,g]
fig,ax=plt.subplots(2,1,figsize=(9,5),layout='constrained')
def r(t):return abs(np.exp(1j*t).mean(-1))
ax[0].plot(r(t),color='#136c84',label='Согласованность фаз')
ax[0].step(np.arange(0,600,10),A.sum((1,2))/(4*len(g)),color='#b65d22',label='Доля внутренних связей',where='post')
ax[0].axvspan(100,500,color='#136c84',alpha=.07)
ax[0].set(xlim=(0,600),xlabel='Время модели')
x=t[500];y=[]
for i in range(200):
 y.append(x);x=advance(x,A[-1],w,.32,.1,10)
ax[1].plot(r(np.array(y)),color='#136c84',label='Только внутренние связи')
ax[1].plot(r(t[500]+np.arange(200)[:,None]*w),color='#b65d22',label='Без связей')
ax[1].set(xlim=(0,200),xlabel='Время после отделения группы')
for a in ax:
 a.spines[['right','top']].set_visible(False);a.set_ylim(0,1.06);a.legend(loc='lower center',ncol=2,fontsize=9);a.grid(alpha=.12)
fig.savefig('example.png',dpi=160)
