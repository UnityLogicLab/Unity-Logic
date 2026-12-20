from pathlib import Path
import csv, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
O=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':11,'axes.labelsize':10,'figure.dpi':155,'axes.spines.top':False,'axes.spines.right':False})
D={r['policy']:r for r in csv.DictReader(open(O/'baseline.csv'))}
ts=[2,3,4,5,6,8]
fig,axs=plt.subplots(1,3,figsize=(10.2,3.25),sharex=True,sharey=True)
for ax,key,title in zip(axs,['capture','errors','memory'],['Зависимость состава ↓','Накопленные ошибки ↓','Институциональная память ↑']):
    for mode,label,c in [('sync','Полная замена','#b47748'),('stagger','Частичная ротация','#276a75')]:
        ax.plot(ts,[float(D[f'{mode}_{t}'][key]) for t in ts],'-o',color=c,label=label,ms=4)
    ax.set_title(title);ax.set_xlabel('Срок, усл. лет');ax.set_xticks(ts);ax.set_ylim(0,1);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(alpha=.22)
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.015))
fig.tight_layout(rect=(0,.10,1,1));fig.savefig(O/'fig1_terms.png',bbox_inches='tight',dpi=200);plt.close(fig)
R=list(csv.DictReader(open(O/'recovery_paths.csv')))
fig,axs=plt.subplots(1,3,figsize=(10.2,3.35),sharex=True,sharey=True)
policies=[('no_rotation','Без ротации','#8b8d91'),('sync_4','Полная, 4 года','#b47748'),('stagger_4','Частичная, 4 года','#276a75'),('mixed_stagger','Разные сроки, частичная','#7077a6')]
for ax,key,title in zip(axs,['capture','errors','memory'],['Зависимость состава','Накопленные ошибки','Память']):
    for pol,label,c in policies:
        a=[r for r in R if r['policy']==pol]
        ax.plot([int(r['year']) for r in a],[float(r[key]) for r in a],color=c,label=label,lw=1.65)
    ax.set_title(title);ax.set_xlabel('Шаг после кризиса');ax.set_ylim(0,1);ax.set_xticks([1,5,10,15,20,24]);ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(alpha=.22)
fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.06))
fig.tight_layout(rect=(0,.15,1,1));fig.savefig(O/'fig2_recovery.png',bbox_inches='tight',dpi=200);plt.close(fig)
