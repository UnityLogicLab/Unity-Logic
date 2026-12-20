import csv,math,pathlib,collections
def read(name):
 with pathlib.Path(__file__).with_name(name).open() as f:return list(csv.reader(f))[1:]
h=read('History.csv')
assert len(h)==2304
for k in range(9):
 pairs=[(int(x),int(y),int(z)) for a,x,y,z in h if int(a)==k]
 assert sorted(x for x,y,z in pairs)==list(range(256))
 assert set(collections.Counter(y for x,y,z in pairs).values())=={2**k}
 assert all(y*2**k+z==x and 0<=z<2**k for x,y,z in pairs)
r=read('Records.csv')
assert len(r)==18
for n,y,b,total in r:assert int(total)*4==int(n)*int(y)*1461*86400*int(b)
e=read('Entropy.csv')
assert len(e)==3
for _,s,b in e:assert math.isclose(float(b),float(s)*math.log2(math.e))
print('PASS UE-059')
