import csv,math,pathlib
root=pathlib.Path(__file__).parent
def save(name,rows):
 with (root/name).open('w',newline='') as f:csv.writer(f).writerows(rows)
save('Entropy.csv',[['region','S_over_k','bits']]+[[r,s,s/math.log(2)] for r,s in [('observable',3.1e104),('inside_CEH',1.2e103),('CEH',2.6e122)]])
save('Records.csv',[['streams','years','bps','bits']]+[[n,y,r,n*y*31557600*r] for n in [1,10**11,10**30] for y in [80,4*10**9] for r in [10**6,10**9,10**15]])
rows=[['shift','start','end','trace']]
for k in range(9):
 for x in range(256):
  rows.append([k,x,x>>k,x%(2**k)])
save('History.csv',rows)
