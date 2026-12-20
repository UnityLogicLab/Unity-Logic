import pandas as pd
d=pd.read_csv('results.csv')
print(d.groupby(['start','threshold','stage'])[['correlation','triangles','live','fixed','new_fixed','period2','distinct_fixed','steps']].mean().round(3).to_string())
for m in (2,3):
 a=d.query('start==@m and threshold==2').pivot(index='seed',columns='stage',values='new_fixed')
 print(a.sum(),(a.late>a.control).sum(),(a.late<a.control).sum())
