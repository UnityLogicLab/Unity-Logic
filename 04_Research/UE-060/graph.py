import matplotlib.pyplot as p,numpy as n
fig,ax=p.subplots(figsize=(8,3))
x=n.logspace(-2,2,500)
ax.semilogx(x,n.sqrt(1+3/(1+x*x)),lw=3,color='#00736C')
for v in [.1,1,10]:
 y=(1+3/(1+v*v))**.5
 ax.scatter(v,y,color='#c25c30',zorder=3)
 ax.annotate(('%.3f'%y).replace('.',','),(v,y),xytext=(7,6),textcoords='offset points')
ax.set(xticks=[.01,.1,1,10,100],xticklabels=['0,01','0,1','1','10','100'],ylim=(.94,2.15),xlabel='Радиус r / b',ylabel='Отношение добавок')
ax.grid(alpha=.22);ax.spines[['top','right']].set_visible(False);fig.tight_layout()
fig.savefig('plot.png',dpi=170)
