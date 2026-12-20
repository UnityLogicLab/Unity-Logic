import numpy as np,matplotlib.pyplot as p
g='#08736c';r='#b64a28'
for i in [1,2]:
 fig,ax=p.subplots(figsize=(8,3));ax.set_xticks(range(9));ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2)
 if i==1:
  k,h,u,e=np.loadtxt('Page.csv',delimiter=',',skiprows=1).T
  ax.plot(k,h,c=g,lw=2,label='Среднее по формуле')
  ax.scatter(k,u,c=r,zorder=3,label='256 состояний')
  ax.set(xlabel='Размер доступной части, кубиты',ylabel='Энтропия, биты',ylim=(-.1,4))
 else:
  k,n,a,b=np.loadtxt('Counts.csv',delimiter=',',skiprows=1).T
  ax.bar(k-.18,b/n*100,.36,color=g,label='Инверсия первого кубита')
  ax.bar(k+.18,a/n*100,.36,color=r,label='Смена фазы')
  ax.set(xlabel='Размер доступной части, кубиты',ylabel='Доля подходящих частей, %')
 ax.legend(frameon=False,loc='upper left',fontsize=9);fig.tight_layout();fig.savefig(f'plot{i}.png',dpi=150)
