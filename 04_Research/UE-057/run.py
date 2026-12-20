import csv, math
from pathlib import Path
root=Path(__file__).parent
c=299792458
gap=1.602176634e-19 # 1 eV
with (root/'Results.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['message','ones','equal_kg','direct_kg','inverse_kg','paired_kg'])
 for i in range(256):
  msg=format(i,'08b')
  n=msg.count('1')
  w.writerow([msg,n,0,n*gap/c**2,-n*gap/c**2,0])
with (root/'Heat.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['T_K','bits','Q_min_J','Q_over_c2_kg'])
 for T in (150,300,600):
  for N in (1,8,8*10**12):
   q=N*1.380649e-23*T*math.log(2)
   w.writerow([T,N,q,q/c**2])
