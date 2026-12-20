import numpy as np, csv, math as m, itertools
def save(name,header,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
G,c,h,k=6.67430e-11,299792458,1.054571817e-34,1.380649e-23
def bh(M):
 r=2*G*M/c**2
 return M,r,m.pi*r*r*c**3/(G*h*m.log(2)),h*c/(4*m.pi*r*k)
save('Scale','kg radius_m entropy_bits kelvin',[bh(M) for M in (1e12,1.98847e30,1.98847e31,1.98847e36)])
def ent(p):
 p=p[p>1e-13];return float(-p@np.log2(p))
def theory(j):
 a,b=sorted((2**j,2**(8-j)))
 return (m.fsum(1/t for t in range(b+1,257))-(a-1)/(2*b))/m.log(2)
rng=np.random.default_rng(61)
def sample():
 z=rng.normal(size=256)+1j*rng.normal(size=256);z/=np.linalg.norm(z)
 return [ent(np.linalg.svd(z.reshape(2**j,-1),compute_uv=False)**2) for j in range(9)]
data=np.array([sample() for _ in range(256)])
save('Samples',' '.join('k'+str(j) for j in range(9)),data)
save('Page','k exact mean se',[(j,theory(j),v.mean(),v.std(ddof=1)/16) for j,v in enumerate(data.T)])
def state(a,b,sign):
 z=np.zeros(256);z[a]=1;z[b]=sign;return z.reshape([2]*8)/m.sqrt(2)
states=[state(0,255,1),state(0,255,-1),state(128,127,1)]
def reduce(z,A):
 u=z.transpose(A+tuple(i for i in range(8) if i not in A)).reshape(2**len(A),-1)
 return u@u.T.conj()
rows=[]
for j in range(9):
 for A in itertools.combinations(range(8),j):
  r,s,t=[reduce(z,A) for z in states]
  H=[ent(np.linalg.eigvalsh(v)) for v in (r,s,t)]
  D=[abs(np.linalg.eigvalsh(r-v)).sum()/2 for v in (s,t)]
  rows.append([''.join(str(i+1) for i in A) or '-',j,*H,*D])
save('Access','sites k H_base H_phase H_flip D_phase D_flip',rows)
save('Counts','k subsets phase_distinct flip_distinct',[(j,m.comb(8,j),*[sum(row[i]>.5 for row in rows if row[1]==j) for i in (-2,-1)]) for j in range(9)])
