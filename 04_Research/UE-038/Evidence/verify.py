import csv
from itertools import permutations
for row in csv.DictReader(open('modes.csv')):
 n=int(row['n']);V=range(n);edges=list(permutations(V,2));ok=marked=closed=strong=silent=0
 for g in range(1<<len(edges)):
  m=[1<<i for i in V]
  for h,(i,j) in enumerate(edges):
   if g>>h&1:m[i]|=1<<j
  for j in V:
   for i in V:
    if m[i]>>j&1:m[i]|=m[j]
  if m[0]!=(1<<n)-1:continue
  ok+=1
  for a in range(1,1<<n):
   if a&1:marked+=1
   if all((a>>i&1) or not m[i]&a for i in V):closed+=1
   if len(set(m))==1:
    strong+=1
    if not a&1:silent+=1
 assert ok*((1<<n)-1)==int(row['total'])
 assert marked==int(row['present_open'])+int(row['present_closed'])
 assert closed==int(row['present_closed']) and int(row['absent_closed'])==0
 print(n,ok,marked,closed,strong,silent)
