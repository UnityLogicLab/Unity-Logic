from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from capture_model import *
root=Path(__file__).parent
names={'central':'Единый центр','closed_peer':'Замкнутая кооптация','mixed_single':'Смешанная','mixed_dual':'Двойное признание','mixed_protected':'Смешанная защищённая'}
colors={'central':'#b45309','closed_peer':'#9333ea','mixed_single':'#64748b','mixed_dual':'#0284c7','mixed_protected':'#047857'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
rows=list(csv.DictReader(open(root/'trajectories.csv')))
fig,ax=plt.subplots(figsize=(7.5,4.0))
for a in LABELS:
 r=[x for x in rows if x['architecture']==a and x['initial']=='clean']
 ax.plot([int(x['year']) for x in r],[100*float(x['p_3plus']) for x in r],label=names[a],color=colors[a],linewidth=2.2 if a=='mixed_protected' else 1.7)
ax.set_xlabel('Условные годы');ax.set_ylabel('P(захват не менее 3 ветвей), %');ax.set_xlim(0,50);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.2);ax.legend(loc='lower right',fontsize=8,frameon=False)
fig.tight_layout();fig.savefig(root/'fig1_risk.png',dpi=210);plt.close(fig)
fig,ax=plt.subplots(figsize=(7.5,4.0));rrows=[]
for a in LABELS:
 T,*_=transition(a,Params());v=initial(NAMES)
 values=[hit_probability(T,v,CLEAN,t) for t in range(31)]
 for t,prob in enumerate(values):rrows.append(dict(architecture=a,year=t,first_clean_probability=prob))
 ax.plot(range(31),[100*x for x in values],label=names[a],color=colors[a],linewidth=2.2 if a=='mixed_protected' else 1.7)
ax.set_xlabel('Условные годы после полного захвата');ax.set_ylabel('Вероятность хотя бы одного восстановления, %');ax.set_xlim(0,30);ax.set_ylim(0,100);ax.grid(axis='y',alpha=.2);ax.legend(loc='lower right',fontsize=8,frameon=False)
fig.tight_layout();fig.savefig(root/'fig2_recovery.png',dpi=210);plt.close(fig)
write('recovery_curve.csv',rrows)
from dataclasses import asdict
import json
(root/'parameters.json').write_text(json.dumps(asdict(Params()),indent=2),encoding='utf-8')
for a in LABELS:
 T,*_=transition(a,Params());assert T.min()>0
print('Figures generated; all baseline transitions strictly positive.')
