import numpy as np
from numpy.polynomial import Polynomial as P
x=P([0,1])
for u in ((1-x)*(.04*(1+4*x)**2+20*x*x)-x*(1+4*x)**2).roots():
 if np.isreal(u) and 0<u.real<1:
  u=u.real;w=1/(1+4*u)
  print(u,w,np.linalg.eigvals([[-1.04-20*(w*u)**2+40*(1-u)*u*w*w,40*(1-u)*w*u*u],[-.08*w,-.02*(1+4*u)]]))
a=np.loadtxt('runs.csv',delimiter=',',skiprows=1)
print(a[64:74,12].max(),a[64:74,13].max())
t,x,w,*_=np.loadtxt('trace.csv',delimiter=',',skiprows=1).T
for i in np.where((x[1:]-.1)*(x[:-1]-.1)<0)[0][-4:]:
 print(t[i],w[i],t[i+1+np.where(x[i+1:]>.5)[0][0]]-t[i] if max(x[i+1:])>.5 else '-')
