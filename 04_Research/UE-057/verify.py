import csv,math,pathlib
def rows(name):
 with pathlib.Path(__file__).with_name(name).open() as f:return list(csv.reader(f))[1:]
r=rows('Results.csv')
assert len(r)==256
for i,(msg,n,e,d,v,p) in enumerate(r):
 assert int(msg,2)==i and len(msg)==8 and int(n)==i.bit_count()
 assert float(e)==float(p)==0 and float(v)==-float(d)
 assert math.isclose(float(d),i.bit_count()*1.782661922e-36)
h=rows('Heat.csv')
assert len(h)==9
for t,n,q,m in h:
 assert math.isclose(float(q),float(t)*float(n)*9.5699296169e-24)
 assert math.isclose(float(m)*8.987551787e16,float(q))
print('PASS UE-057')
