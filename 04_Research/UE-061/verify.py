import csv,math,statistics as st
def rows(f):
 with open(f+'.csv') as fp:return list(csv.reader(fp))[1:]
a=rows('Scale');assert len(a)==4
for M,r,B,T in a:
 M,r,B,T=map(float,(M,r,B,T))
 assert math.isclose(r/M,1.485232054e-27)
 assert math.isclose(T*B*1.380649e-23*math.log(2),M*299792458**2/2)
s=rows('Samples');p=rows('Page');assert len(s)==256 and len(p)==9
for j,(k,H,u,e) in enumerate(p):
 v=[float(x[j]) for x in s];H,u,e=map(float,(H,u,e))
 m=2**min(j,8-j);n=256//m
 assert j==int(k) and abs(H-(sum(1/i for i in range(n+1,257))-(m-1)/(2*n))/math.log(2))<1e-12
 assert abs(u-st.mean(v))<1e-12 and abs(e-st.stdev(v)/16)<1e-12
 assert abs(H-u)<4*e+1e-12
a=rows('Access'); assert len(a)==len(set(r[0] for r in a))==256
for mask,k,*vals in a:
 k=int(k);assert k==len(mask.strip('-'))
 target=[int(0<k<8)]*3+[int(k==8),int(k>=2 and '1' in mask)]
 assert max(abs(float(x)-y) for x,y in zip(vals,target))<1e-12
assert len(rows('Counts'))==9
for i,row in enumerate(rows('Counts')):
 assert list(map(int,row))==[i,math.comb(8,i),int(i==8),math.comb(7,i-1) if i>=2 else 0]
print('PASS UE-061')
