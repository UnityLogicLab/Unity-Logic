"""UE-ORG-002: finite 64-state Markov model of appointment dependence and recovery.
All parameters are illustrative, not estimated. Python 3 + NumPy. No random sampling.
"""
from pathlib import Path
from itertools import product
from dataclasses import dataclass, replace
import csv, json, math
import numpy as np

OUT=Path(__file__).parent
NAMES=("R","E","S","K","C")
STATE=np.array(list(product((0,1),repeat=5)),dtype=int)
FULL=np.array([(z,*s) for z in (0,1) for s in STATE],dtype=int)
X=FULL[:,1:]; Z=FULL[:,0]; COUNT=X.sum(1)
CLEAN=COUNT==0; SYSTEM=COUNT>=3; RC=(X[:,0]*X[:,4])==1; ALL=COUNT==5
LABELS=("central","closed_peer","mixed_single","mixed_dual","mixed_protected")
IDX={tuple(v):i for i,v in enumerate(FULL)}
@dataclass(frozen=True)
class Params:
    q0:float=.06; q1:float=.30
    shock_start:float=.08; shock_end:float=.50
    r:tuple=(.50,.50,.25,1/3,1/3)
    scale:float=1.
    accept_captured0:float=.25; accept_captured1:float=.65
    accept_clean0:float=.90; accept_clean1:float=.75
    tries:int=2
    internal:float=.10; external_base:float=.02; external_protected:float=.18
    external_crisis_multiplier:float=.40; internal_crisis_multiplier:float=.50
    sync:float=0. # mixture of independent and common-clock renewal
    horizon:int=50

def candidate_probability(x,z,architecture,p):
    # x is branch capture by a common improper influence, not ideological alignment.
    b=p.q1 if z else p.q0
    if architecture=="central": influence=[.20*x[0],.80*x[0],.80*x[0],.80*x[0],.80*x[0]]
    elif architecture=="closed_peer": influence=[.20*x[0],.75*x[1],.75*x[2],.75*x[3],.75*x[4]]
    else: influence=[.20*x[0],.80*x[0],.75*x[2],.65*x[3],.80*x[0]]
    influence=np.minimum(np.asarray(influence)*p.scale,.95)
    return b+(1-b)*influence

def appointment(x,z,architecture,p):
    q=candidate_probability(x,z,architecture,p)
    after=q.copy(); fail=np.zeros(5)
    if architecture in ("mixed_dual","mixed_protected"):
        f=p.accept_captured1 if z else p.accept_captured0
        g=p.accept_clean1 if z else p.accept_clean0
        for j in (2,4):
            c=q[j]*f; h=(1-q[j])*g; n=1-c-h
            assert 0<=n<=1
            # Up to k independent nominees. If none confirmed, incumbent persists.
            rejected_all=n**p.tries
            geom=sum(n**i for i in range(p.tries))
            after[j]=c*geom+rejected_all*x[j]
            fail[j]=rejected_all
    return after,fail

def correction(x,z,architecture,p):
    # Correction uses previous-period institutional availability; control cannot correct itself.
    internal=p.internal*(p.internal_crisis_multiplier if z else 1.)
    ext=p.external_protected if architecture=="mixed_protected" else p.external_base
    ext*=p.external_crisis_multiplier if z else 1.
    own=np.array([internal*(1-x[4])]*4+[0.])
    return 1-(1-own)*(1-ext)

def renewal_shared(r):
    # common U uniform; renew j iff U<r_j. Exact mixture over threshold intervals
    levels=sorted(set([0.,1.,*r]))
    return [(np.array([(a+b)/2<rj for rj in r],int),b-a) for a,b in zip(levels[:-1],levels[1:]) if b>a]

def prob_vector(q):
    # Probability of each of 32 branch configurations conditional on 5 Bernoulli marginals.
    return np.prod(np.where(STATE==1,q[None,:],1-q[None,:]),axis=1)

def transition(architecture,p):
    T=np.zeros((64,64)); fail=np.zeros((64,5)); repl=np.zeros((64,5))
    r=np.asarray(p.r); shared=renewal_shared(p.r)
    for i,(z,*row) in enumerate(FULL):
        x=np.array(row); z1prob=(p.shock_start if z==0 else 1-p.shock_end)
        for z1,w in [(0,1-z1prob),(1,z1prob)]:
            if not w: continue
            a,f=appointment(x,z1,architecture,p); d=correction(x,z1,architecture,p)
            q=((1-r)*x+r*a)*(1-d)
            dist=(1-p.sync)*prob_vector(q)
            if p.sync:
                for mask,m in shared:
                    qq=((1-mask)*x+mask*a)*(1-d)
                    dist+=p.sync*m*prob_vector(qq)
            T[i,32*z1:32*(z1+1)]=w*dist
            fail[i]+=w*r*f
            repl[i]+=w*r*(1-f)
    assert np.min(T)>=-1e-12 and np.allclose(T.sum(1),1,atol=1e-12)
    return T,fail,repl

def initial(captured=(),pressure=0):
    v=np.zeros(64);v[IDX[(pressure,*[int(n in captured) for n in NAMES])]]=1
    return v
def stationary(T):
    v=initial()
    for i in range(20000):
        u=v@T
        if np.max(abs(u-v))<1e-13:break
        v=u
    assert np.max(abs(u@T-u))<1e-11
    return u
def hit_probability(T,v,target,years):
    # Probability of having visited target at or before the given year.
    u=v.copy();u[target]=0
    for _ in range(years):
        u=u@T;u[target]=0
    return 1-u.sum()
def first_hit_mean(T,v,target):
    keep=~target;A=np.eye(keep.sum())-T[np.ix_(keep,keep)]
    t=np.linalg.solve(A,np.ones(keep.sum()))
    assert np.min(t)>=-1e-8
    return float(v[keep]@t)

def metrics(v):
    return dict(mean_captured=float(v@COUNT),p_clean=float(v@CLEAN),p_3plus=float(v@SYSTEM),p_RC=float(v@RC),p_all=float(v@ALL),p_pressure=float(v@Z),
                **{f'p_{n}':float(v@X[:,j]) for j,n in enumerate(NAMES)})

def summarize(architecture,p,T,F,R):
    v0=initial();v=v0@np.linalg.matrix_power(T,p.horizon); st=stationary(T)
    severe=initial(NAMES)
    base=metrics(v); base.update({f"stationary_{k}":x for k,x in metrics(st).items()})
    base.update(ever_3plus_50=hit_probability(T,v0,SYSTEM,p.horizon),
                recover5=hit_probability(T,severe,CLEAN,5),recover10=hit_probability(T,severe,CLEAN,10),
                recover20=hit_probability(T,severe,CLEAN,20),recovery_mean=first_hit_mean(T,severe,CLEAN),
                mean_failed_confirmation=float(st@F.sum(1)),mean_accepted_renewals=float(st@R.sum(1)))
    return base

def write(n,rows):
    with open(OUT/n,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def fmt(x):return f'{100*x:.2f}%'
def tests():
    base=Params()
    for a in LABELS:
        T,F,R=transition(a,base)
        assert np.all(F>=0) and np.all(R>=0)
        assert np.allclose((F+R).sum(1),sum(base.r),atol=1e-12)
        # Common-clock correlations do not alter conditional marginal probabilities in one step.
        T1,*_=transition(a,replace(base,sync=1.))
        assert np.allclose(T@X,T1@X,atol=1e-12)
        # At zero exogenous risk, clean configuration with no pressure cannot become captured.
        T0,*_=transition(a,replace(base,q0=0.,q1=0.,shock_start=0.))
        assert np.allclose(initial()@T0@COUNT,0.,atol=1e-12)
    # No filtering at f=g=1 makes mixed dual exactly mixed single even with multiple attempts.
    p=replace(base,accept_captured0=1.,accept_captured1=1.,accept_clean0=1.,accept_clean1=1.)
    assert np.allclose(transition("mixed_single",p)[0],transition("mixed_dual",p)[0])
    # With no extra corrective effectiveness, protected equals dual.
    p=replace(base,external_protected=base.external_base)
    assert np.allclose(transition("mixed_dual",p)[0],transition("mixed_protected",p)[0])
    print('All tests passed: normalization, marginal equivalence, zero-risk, limiting architectures.',flush=True)

def main():
    tests();p=Params();rows=[];traj=[];cond=[];cube=[]
    for a in LABELS:
        T,F,R=transition(a,p); res=summarize(a,p,T,F,R)
        rows.append(dict(architecture=a,**res))
        for init_name,caps in [('clean',()),('congress',('R',)),('control',('C',)),('congress_control',('R','C')),('all',NAMES)]:
            v=initial(caps)
            for year in range(p.horizon+1):
                traj.append(dict(architecture=a,initial=init_name,year=year,**metrics(v)))
                if year!=p.horizon:v=v@T
        for i,state in enumerate(FULL):
            for j,next_state in enumerate(FULL):
                cube.append(dict(architecture=a,pressure=int(state[0]),state=''.join(map(str,state[1:])),next_pressure=int(next_state[0]),next_state=''.join(map(str,next_state[1:])),probability=float(T[i,j])))
        for init_name,caps in [('R',('R',)),('C',('C',)),('RC',('R','C')),('ALL',NAMES)]:
            v=initial(caps); cond.append(dict(architecture=a,initial=init_name,first_clean_5=hit_probability(T,v,CLEAN,5),first_clean_10=hit_probability(T,v,CLEAN,10),first_clean_20=hit_probability(T,v,CLEAN,20),mean_years_first_clean=first_hit_mean(T,v,CLEAN)))
        print(a,'mean',round(res['stationary_mean_captured'],3),'P>=3',fmt(res['stationary_p_3plus']),'P(R&C)',fmt(res['stationary_p_RC']),'ever50',fmt(res['ever_3plus_50']),'recover10',fmt(res['recover10']),'mean_recovery',round(res['recovery_mean'],2),flush=True)
    write('baseline.csv',rows);write('trajectories.csv',traj);write('transition_matrices.csv',cube);write('recovery.csv',cond)
    # Robustness: all 3*3*3*3 = 81 combinations of common pressure,
    # influence dependence, filter quality and outside correction.
    sens=[]
    for start,scale,f,ext in product((.02,.08,.20),(.5,1.,1.25),(.15,.35,.80),(.02,.10,.25)):
        pp=replace(p,shock_start=start,scale=scale,accept_captured0=f,accept_captured1=min(.95,f+.40),external_protected=ext)
        for a in ("central","mixed_single","mixed_dual","mixed_protected"):
            T,F,R=transition(a,pp);s=stationary(T);m=metrics(s)
            sens.append(dict(shock_start=start,scale=scale,accept_captured=f,external_protected=ext,architecture=a,**m,failed_confirmation=float(s@F.sum(1)),recover10=hit_probability(T,initial(NAMES),CLEAN,10)))
    write('sensitivity.csv',sens)
    # Orthogonal stress scenarios, include synchronized replacement,
    # common pressure or loss of independence of review panels.
    stress=[]
    cases={
        'baseline':p,
        'synchronized_terms':replace(p,sync=1.),
        'prolonged_pressure':replace(p,shock_start=.20,shock_end=.20,q1=.50),
        'weak_confirmation':replace(p,accept_captured0=.85,accept_captured1=.95),
        'captured_external_review':replace(p,external_protected=.02),
        'both_safeguards_fail':replace(p,accept_captured0=.90,accept_captured1=.97,external_protected=.02),
        'one_nomination':replace(p,tries=1),
        'four_nominations':replace(p,tries=4),
        'slow_replacement':replace(p,r=(.25,.25,.125,1/6,1/6)),
        'no_internal_oversight':replace(p,internal=0.),
    }
    for label,pp in cases.items():
        for a in LABELS:
            T,F,R=transition(a,pp);s=stationary(T);m=metrics(s)
            stress.append(dict(scenario=label,architecture=a,**m,failed_confirmation=float(s@F.sum(1)),recover5=hit_probability(T,initial(NAMES),CLEAN,5),recover10=hit_probability(T,initial(NAMES),CLEAN,10),mean_recovery=first_hit_mean(T,initial(NAMES),CLEAN)))
    write('stress.csv',stress)
    # Exploratory link to UE-ORG-001: same decision route in all variants, conditional on captured bodies.
    # Do not infer any real-world probability; two uncalibrated models are being composed.
    from ue_org_001_model import aggregate
    h_by_x=np.array([aggregate('selective_protected',captured=tuple(n for n,c in zip(NAMES,x) if c))['bad_approve'] for x in STATE])
    g_by_x=np.array([aggregate('selective_protected',captured=tuple(n for n,c in zip(NAMES,x) if c))['good_approve'] for x in STATE])
    # previous model assumption: external panels remain independent, even under common recruitment pressure.
    coupled=[]
    for a in LABELS:
        T,F,R=transition(a,p);v=stationary(T);coupled.append(dict(architecture=a,model_bad_approval=float(v@np.tile(h_by_x,2)),model_good_approval=float(v@np.tile(g_by_x,2))))
    write('coupled_decisions.csv',coupled)
    print('Wrote baseline, trajectories, transitions, recovery, sensitivity, stress and coupled decisions.',flush=True)
if __name__=='__main__':main()
