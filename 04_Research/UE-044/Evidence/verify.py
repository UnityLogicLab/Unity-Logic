import pandas as pd
a=pd.read_csv('extra/runs.csv').query('blocks==1 and T==12000').set_index('seed')
b=pd.read_csv('fine/runs.csv').set_index('seed')
for col in ['low20','low35','low50']:
 assert (a[col].eq(0)==b[col].eq(0)).all()
 print(col,a[col].eq(0).sum())
assert len(pd.read_csv('runs.csv'))+len(pd.read_csv('extra/runs.csv'))+len(b)==684
print(a.low35.mean(), a.opposite.mean(),a.minup.min())
