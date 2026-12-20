import pandas as pd,numpy as np, matplotlib.pyplot as plt
d=pd.read_csv('results.csv')
a=pd.read_csv('sequential.csv')
assert len(d)==576 and len(a)==480
s=d.groupby(['start','threshold','stage'])[['live','fixed','new_fixed','period2','distinct_fixed']].sum()
print(s)
s.to_csv('totals.csv')
p=d.query('start==2 and threshold==2')
print(p.groupby('stage')[['correlation','triangles','swaps']].mean())
b=p.pivot(index='seed',columns='stage',values='live')
e=a.groupby(['seed','stage']).new.mean().unstack()
print(a.groupby('stage').sum())
for z in (b,e):
 v=z.late-z.control
 print((v>0).sum(),(v==0).sum(),(v<0).sum(),v.mean()/4.96,np.percentile(np.random.default_rng(77).choice(v.values,(20000,48)).mean(1)/4.96,[2.5,97.5]))
print(a.groupby(['stage','order']).new.sum(),p.query('new_fixed>0').groupby('stage').size())
fig,axes=plt.subplots(1,2,figsize=(9,4),layout='constrained')
for ax,z,title in zip(axes,[b,e],['Общий такт','Поочерёдное обновление']):
 for x,y in zip(z.control/4.96,z.late/4.96):ax.plot([0,1],[x,y],color='#187983',lw=.9,alpha=.35)
 means=[z.control.mean()/4.96,z.late.mean()/4.96]
 ax.plot([0,1],means,'o-',lw=3,color='#b34b21')
 ax.set(xticks=[0,1],xticklabels=['Контроль','По истории'],xlim=(-.17,1.17),title=title,ylim=(0,16))
 ax.spines[['right','top']].set_visible(False);ax.grid(axis='y',alpha=.15)
 for j,m in enumerate(means):ax.text(j,m+.6,('%.2f'%m).replace('.',',')+' %',ha='center',color='#923317',weight='bold',bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=1))
axes[0].set_ylabel('Доля пар с сохраняющейся активностью, %')
fig.savefig('comparison.png',dpi=170)
print(b.max(),e.max())
