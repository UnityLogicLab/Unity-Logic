from pathlib import Path
import csv
S=set(range(7))
def mask(x,y):
 return sum(1<<j for j,c in enumerate((4,2,1)) if x^((x^y)&c) not in S or y^((x^y)&c) not in S)
with Path(__file__).with_name('windows.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow('cycle step start end witnessed next_two'.split())
 for i,cycle in enumerate(((6,5,3),(0,1,3,2,6,4,5,4))):
  for j,x in enumerate(cycle):
   y,z=cycle[(j+1)%len(cycle)],cycle[(j+2)%len(cycle)]
   a=mask(x,y);b=mask(y,z)
   assert (a|b)==(7 if i==0 else 0)
   w.writerow([i+1,j,format(x,'03b'),format(y,'03b'),a,a|b])
print('windows OK')
