import matplotlib.pyplot as plt
import pandas as pd
fig,axs=plt.subplots(3,1,figsize=(9,5.6),layout='constrained',sharex=True)
for ax,path,h,title in zip(axs,['','','extra/'],[0,10,10],['Одинаковые элементы, связь 0,05','Разные элементы, связь 0,05','Разные элементы, связь 0,002']):
 a=pd.read_csv(path+'series.csv');z=a[(a.blocks==1)&(a.h==h)].iloc[:,3:].values.T
 ax.imshow(z,aspect='auto',extent=(2220,2400,32,0),vmin=0,vmax=.9,cmap='magma',interpolation='nearest')
 ax.set_title(title,loc='left',fontsize=11);ax.set_ylabel('Узел');ax.set_yticks([4,12,20,28]);ax.set_xticks(range(2220,2401,20))
axs[-1].set_xlabel('Время модели')
fig.savefig('patterns.png',dpi=170)
