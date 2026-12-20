import pandas as pd
d=pd.concat([pd.read_csv('runs.csv'),pd.read_csv('extra/runs.csv'),pd.read_csv('fine/runs.csv')])
d['coverage']=d.low35==0
d['live']=(d.minup>=5)&d.coverage
d['strict']=d.low50==0
d['mild']=d.low20==0
k=['blocks','heterogeneity','random_start','coupling','dt','T']
z=d.groupby(k).agg(n=('seed','size'),live=('live','sum'),mild=('mild','sum'),strict=('strict','sum'),opposed=('opposite','mean'),low=('low35','mean'),minup=('minup','min'),floor=('minmax','min')).reset_index()
z.to_csv('summary.csv',index=False)
print(z.query('random_start==0 and heterogeneity==10 or blocks==0 and heterogeneity==0 and random_start==1').round(4).to_string(index=False))
