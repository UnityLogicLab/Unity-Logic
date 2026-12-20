from pathlib import Path
from math import log,exp,expm1
import csv
root=Path(__file__).parent
k=1.380649e-23/1.602176634e-19 # eV/K
year=31557600
f=1e9
N=8*10**12
def barrier(n,y,t):
 return k*t*log(n*y*year*f/(-log(.99)))
def risk(n,y,t,b):
 return -expm1(-n*y*year*f*exp(-b/(k*t)))
with (root/'Results.csv').open('w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['bits','years','K','barrier_eV','risk_at_300K_design','risk_at_1.5eV'])
 for n in [1,N]:
  for y in [1,10,100,1e6,13.8e9]:
   for t in [250,300,310,330,350]:
    w.writerow([n,y,t,barrier(n,y,t),risk(n,y,t,barrier(n,y,300)),risk(n,y,t,1.5)])
with (root/'Refresh.csv').open('w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['period_years','period_risk','century_risk','risk_two_or_more_in_any_period'])
 for y in [100,10,1]:
  a=-log(.99)*y/100
  w.writerow([y,-expm1(-a),-expm1(-a*(100/y)),-expm1((log(1+a)-a)*(100/y))])
