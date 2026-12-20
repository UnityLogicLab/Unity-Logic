from recompute import *
from scipy.optimize import minimize_scalar, brentq
def ue008():
    rows=[]
    raw=pd.read_csv(source/'UE008.csv')
    for r in raw.itertuples():
        a=F(str(r.generalist_capacity));q=F(str(r.failure_probability));s=int(r.specialists);prob=F(0);mean=F(0)
        g=8-s
        for z in product([0,1],repeat=8):
            missing=sum(not any(z[j] for j in range(i,s,4)) for i in range(4))
            n=min(4,4-missing+floor(a*sum(z[s:])))
            weight=(1-q)**sum(z)*q**(8-sum(z))
            prob+=weight*(n==4);mean+=weight*n
        rows.append(dict(generalist_capacity=float(a),failure_probability=float(q),specialists=s,success_probability=float(prob),expected_functions=float(mean)))
    compare('UE008',rows,['generalist_capacity','failure_probability','specialists'])
def ue010():
    rows=[]
    raw=pd.read_csv(source/'UE010.csv')
    for (m,d,c,q),g in raw.groupby(['m','d','c','q']):
        q=F(str(q));capacity=max(F(0),F(3,2)-F(str(c))*(d-1))
        access=[sum(1<<((i+j)%m) for j in range(d)) for i in range(6)]
        # Exact probabilities, capacities and constraints.
        recipients=[sum(1<<i for i,mask in enumerate(access) if mask&t) for t in range(1<<m)]
        probs=[F(0)]*(1<<m)
        for z in range(64):
            weight=(1-q)**z.bit_count()*q**(6-z.bit_count())
            ok=[True]+[False]*((1<<m)-1)
            for t in range(1,1<<m):
                ok[t]=capacity*(z&recipients[t]).bit_count()>=t.bit_count() and all(ok[t^(1<<j)] for j in range(m) if t>>j&1)
            for t,v in enumerate(ok):
                if v:probs[t]+=weight
        for r in g.itertuples():
            rows.append(dict(m=m,d=d,c=c,q=float(q),theta=r.theta,M=sum(p>=F(str(r.theta)) for p in probs),full=float(probs[-1]),mean=float(sum(probs)),capacity=float(6*capacity)))
    compare('UE010',rows,['m','d','c','q','theta'])
def ue006():
    # Recover 18 model cases from the manuscript; original CSV not available.
    rows=[]
    N=60
    for name,spec in [('ring',4-2*np.cos(2*np.pi*np.arange(1,N)/N)-2*np.cos(4*np.pi*np.arange(1,N)/N)),('complete',np.full(N-1,4*N/(N-1)))]:
        for dp,sigma in product([.25,1.,4.],repeat=2):
            def loss(g):
                h=1/(1+g*spec)
                b=dp*np.mean((1-h)**2);v=sigma/N*(1+np.sum(h*h))
                return b,v,b+v
            def derivative(g):
                return 2*np.sum(spec*((dp/(N-1))*g*spec-sigma/N)/(1+g*spec)**3)
            grid=np.geomspace(1e-6,1e5,2000)
            candidates=[0.,float('inf')]
            vals=[derivative(g) for g in grid]
            for l,r,fl,fr in zip(grid[:-1],grid[1:],vals[:-1],vals[1:]):
                if fl*fr<0:candidates.append(brentq(derivative,l,r,xtol=1e-13))
            def evaluate(g):return (dp,sigma/N,dp+sigma/N) if np.isinf(g) else loss(g)
            g=min(candidates,key=lambda z:evaluate(z)[2]);b,v,j=evaluate(g)
            rows.append(dict(architecture=name,Dp=dp,sigma2=sigma,g_opt=g,bias=b,variance=v,total_loss=j))
    pd.DataFrame(rows).to_csv(out/'UE006_reconstructed.csv',index=False)
    print('UE006 18 manuscript model cases reconstructed; source CSV unavailable; grid derivative brackets not global proof.',flush=True)
if __name__=='__main__':
    ue008();ue010();ue006()
