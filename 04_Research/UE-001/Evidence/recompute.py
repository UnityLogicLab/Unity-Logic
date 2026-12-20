"""Independent reconstruction from the manuscript and recovered CSVs. Python 3, numpy, pandas."""
from pathlib import Path
from itertools import combinations,product
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import comb,floor,sqrt
import numpy as np
import pandas as pd
import os
base=Path(__file__).resolve().parent
source=base/'data'; out=base/'generated'; out.mkdir(exist_ok=True)
def compare(name, rows, keys):
    a=pd.DataFrame(rows); b=pd.read_csv(source/f'{name}.csv')
    a=a[b.columns].sort_values(keys).reset_index(drop=True); b=b.sort_values(keys).reset_index(drop=True)
    assert a.shape==b.shape,(name,a.shape,b.shape)
    for col in b:
        if col in keys or not pd.api.types.is_numeric_dtype(b[col]):
            assert a[col].equals(b[col]) or np.allclose(a[col],b[col]),(name,col)
        else:
            assert np.allclose(a[col],b[col],rtol=1e-7,atol=1e-9),(name,col,np.max(abs(a[col]-b[col])))
    a.to_csv(out/f'{name}_recomputed.csv',index=False)
    print(name,len(a),'MATCH',flush=True)
def graphs():
    arr1=[];arr2=[]
    for n in range(1,6):
        es=list(combinations(range(n),2)); G=2**len(es); L=2**n
        c=Counter(); connected=0; parity=set()
        for bits in product([0,1],repeat=len(es)):
            adj=[set() for i in range(n)]
            for (i,j),v in zip(es,bits):
                if v: adj[i].add(j);adj[j].add(i)
            parity.add(tuple(len(x)%2 for x in adj)); seen={0}; todo=[0]
            while todo:
                for j in adj[todo.pop()]-seen: seen.add(j);todo.append(j)
            connected+=len(seen)==n
            for lab in product([0,1],repeat=n): c[(int(len(set(lab))>1),int(any(bits)))]+=1
        arr1.append(dict(n=n,graphs=G,labelings=L,D0C0=c[0,0],D0C1=c[0,1],D1C0=c[1,0],D1C1=c[1,1],connected_graphs=connected))
        arr2.append(dict(n=n,models=G*L,graph_reducts=G,label_fiber=L,label_reducts=L,graph_fiber=G,restricted_models=G,parity_vectors=len(parity),parity_fiber=G//len(parity)))
    compare('UE001',arr1,['n']);compare('UE002',arr2,['n'])
def maps():
    rows=[]
    for n in range(1,7):
        c=Counter()
        for f in product(range(n),repeat=n):
            lengths=[]
            for i in range(n):
                seen={}; j=i
                while j not in seen: seen[j]=len(seen);j=f[j]
                lengths.append(len(seen)-seen[j])
            fixed=all(k==1 for k in lengths)
            c['fixed_only']+=fixed;c['single_global_fixed']+=fixed and sum(f[i]==i for i in range(n))==1
            c['nontrivial_cycle']+=not fixed;c['bijective']+=len(set(f))==n
        rows.append(dict(n=n,total=n**n,**c))
    compare('UE003',rows,['n'])
def edges():
    raw=pd.read_csv(source/'UE005.csv'); rows=[]
    for graph,g in raw.groupby('graph'):
        n=int(max(g.u.max(),g.v.max()))+1
        A=np.ones((n,n))-np.eye(n)
        for u,v in zip(g.u,g.v): A[u,v]=A[v,u]=0
        assert np.all(A.sum(0)==4)
        L=np.diag(A.sum(0))-A; ev=np.linalg.eigvalsh(L); l2=ev[1]
        print('UE005',graph,'lambda2',l2,'multiplicity',np.count_nonzero(np.isclose(ev,l2,rtol=1e-8,atol=1e-10)),flush=True)
        D=np.where(A>0,1.,np.inf);np.fill_diagonal(D,0)
        for k in range(n): D=np.minimum(D,D[:,k,None]+D[None,k,:])
        denom=n*(n-1)
        for u,v in zip(g.u,g.v):
            new=np.minimum(D,np.minimum(D[:,u,None]+1+D[None,v,:],D[:,v,None]+1+D[None,u,:]))
            b=np.eye(n)[u]-np.eye(n)[v]
            rows.append(dict(graph=graph,u=u,v=v,distance=D[u,v],path_gain=(D-new).sum()/denom,affected_fraction=(new<D).sum()/denom,spectral_gain=max(0,np.linalg.eigvalsh(L+np.outer(b,b))[1]-l2)))
    compare('UE005',rows,['graph','u','v'])
def regulation():
    raw=pd.read_csv(source/'UE007.csv');rows=[]
    for row in raw.itertuples():
        g=row.gain;v=row.free_noise;r=row.rank
        if row.architecture=='uniform':
            h=1/(1+g);b=(1-h)**2;f=v*h*h;c=h*h
        else:
            b=0;f=v;c=(1+g*60/r)**-2
        rows.append(dict(rank=r,free_noise=v,gain=g,architecture=row.architecture,bias=b,free_noise_residual=f,constraint_noise_residual=c,total_loss=b+f+c))
    compare('UE007',rows,['rank','free_noise','gain','architecture'])
    raw=pd.read_csv(source/'UE007_misalignment.csv');rows=[]
    P=np.diag([1.]*6+[0.]*54);Q=np.eye(60)-P
    for angle in raw.angle_deg:
        t=np.deg2rad(angle); V=np.zeros((60,6));V[:6]=np.eye(6)*np.cos(t);V[6:12]=np.eye(6)*np.sin(t)
        H=np.eye(60)-(10/11)*V@V.T
        Sp=60/54*Q;Se=10*P
        b=np.trace((H-np.eye(60))@Sp@(H-np.eye(60)).T)/60
        noise=np.trace(H@Se@H.T)/60
        c=np.trace(P@H@(Sp+Se)@H.T@P)/60
        rows.append(dict(angle_deg=angle,bias=b,noise=noise,constraint_error=c,total_loss=b+noise))
    compare('UE007_misalignment',rows,['angle_deg'])
def risk():
    raw=pd.read_csv(source/'UE009.csv');rows=[];diff=[]
    for r in raw.itertuples():
        n=int(r.n);q,k,rho,lam=map(lambda v:F(str(v)),[r.q,r.k,r.rho,r.lam])
        probs=defaultdict(F)
        for x in range(2):
            for j in range(n):
                R=100-60*((1-lam)*x+lam*F(x+j,n))-k*lam*lam
                probs[R]+=(1-rho)*comb(n-1,j)*q**(x+j)*(1-q)**(n-x-j)
        probs[100-k*lam*lam]+=rho*(1-q);probs[40-k*lam*lam]+=rho*q
        assert sum(probs.values())==1
        m=sum(x*p for x,p in probs.items());v=sum((x-m)**2*p for x,p in probs.items())
        acc=F(0);goal=None
        for x,p in sorted(probs.items(),reverse=True):
            acc+=p
            if acc>=F(19,20):goal=floor(x);break
        assert goal is not None
        assert np.isclose(float(m),r.mean,rtol=1e-10,atol=1e-10)
        assert np.isclose(sqrt(float(v)),r.sd,rtol=1e-10,atol=1e-10)
        rec=dict(n=n,q=float(q),k=float(k),rho=float(rho),lam=float(lam),mean=float(m),sd=sqrt(float(v)),goals95=goal)
        rows.append(rec)
        if goal!=r.goals95:
            oldprob=sum(p for x,p in probs.items() if x>=r.goals95)
            diff.append(dict(**rec,old_goals95=r.goals95,old_success_probability=f'{float(oldprob):.17g}',old_probability_exact=str(oldprob),deficit_exact=str(F(19,20)-oldprob)))
    pd.DataFrame(rows).to_csv(out/'UE009_exact.csv',index=False)
    pd.DataFrame(diff).to_csv(out/'UE009_discrepancies.csv',index=False)
    print('UE009',len(rows),'mean/sd MATCH, exact threshold differences:',len(diff),flush=True)
def feasibility():
    raw=pd.read_csv(source/'UE011.csv');rows=[]
    arch={'local':[{i} for i in range(6)],'pair':[{i//2*2,i//2*2+1} for i in range(6)],'ring':[{i,(i+1)%6} for i in range(6)],'universal':[set(range(6)) for i in range(6)]}
    for name,a in arch.items():
        cuts=[(s,sum(bool(x&s) for x in a)) for n in range(1,7) for c in combinations(range(6),n) for s in [set(c)]]
        for d in product(range(4),repeat=6):
            margin=min(r-sum(d[j] for j in s) for s,r in cuts)
            rows.append(dict(architecture=name,**{f'd{i+1}':x for i,x in enumerate(d)},total=sum(d),margin=margin,feasible=int(margin>=0)))
    compare('UE011',rows,['architecture']+[f'd{i+1}' for i in range(6)])
    print('UE011 counts',pd.DataFrame(rows).groupby('architecture').feasible.sum().to_dict(),flush=True)
def markov():
    raw=pd.read_csv(source/'UE015.csv');rows=[]
    for r in raw.itertuples():
        q,a=r.q,r.a;n=6;N=np.zeros((7,7));R=np.zeros((7,7))
        for k in range(7):
            for i in range(k+1):
                for j in range(n-k+1):
                    N[k,k-i+j]+=comb(k,i)*comb(n-k,j)*q**(i+j)*(1-q)**(n-i-j)
            if k==3:R[k,k]=1
            else:R[k,k]+=1-a;R[k,0 if k<3 else 6]+=a
        P=N@R;assert np.allclose(P.sum(1),1)
        v=np.eye(7)[0];accuracy={}
        for t in range(1,101):
            v=v@P
            if t in [1,10,50,100]:accuracy[f'accuracy{t}']=sum(v[:3])+v[3]/2
        exit_mean=np.linalg.solve(np.eye(3)-P[:3,:3],np.ones(3))[0]
        rows.append(dict(q=q,a=a,**accuracy,first_exit_mean=exit_mean))
    compare('UE015',rows,['q','a'])
def adaptive():
    N=12;B=24.;steps=3000;rng=np.random.default_rng(14014);rows=[]
    edges=np.array(list(combinations(range(N),2)));M=len(edges);incident=[np.flatnonzero((edges==i).any(axis=1)) for i in range(N)]
    V=np.eye(N)[edges[:,0]]-np.eye(N)[edges[:,1]]
    for trial in range(40):
        p=rng.normal(size=N);p-=p.mean();p/=np.sqrt(np.mean(p*p))
        proposals=[rng.choice(incident[rng.integers(N)],2,replace=False) for _ in range(steps)]
        for mode in ['adaptive','random','fixed']:
            w=np.full(M,B/M);x=np.linalg.solve(np.eye(N)+(V.T*w)@V,p);initial=p@x/N;accepted=0
            for a,b in proposals:
                if mode=='fixed':break
                if mode=='adaptive' and (V[a]@x)**2>(V[b]@x)**2:a,b=b,a
                delta=min(.05,w[a])
                if delta<1e-12:continue
                z=w.copy();z[a]-=delta;z[b]+=delta
                y=np.linalg.solve(np.eye(N)+(V.T*z)@V,p)
                if mode=='random' or p@y<=p@x+1e-12:w=z;x=y;accepted+=1
            rows.append(dict(trial=trial,mode=mode,initial=initial,final=p@x/N,edges=np.sum(w>1e-8),max_weight=w.max(),accepted=accepted,budget=w.sum(),weighted_contrast=np.sum(w*(V@p)**2)/B))
    compare('UE014',rows,['trial','mode'])
if __name__=='__main__':
    for f in [graphs,maps,edges,regulation,risk,feasibility,markov,adaptive]:f()
