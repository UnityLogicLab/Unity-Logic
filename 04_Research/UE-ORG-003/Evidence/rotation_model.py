"""UE-ORG-003: cohort renewal model. Illustrative, not calibrated.
States are bounded continuous stocks, not estimates of people or moral character.
Common random numbers across all policies. Run: python rotation_model.py
"""
from pathlib import Path
from dataclasses import dataclass, asdict, replace
from itertools import product, permutations
import csv,json
import numpy as np
OUT=Path(__file__).resolve().parent
BRANCHES=("R","E","S","K","C")
# R Congress; E executive; S elders; K scientific council; C charter/ethics.
# Nomination source matrix: mixed architecture, not a fit to data.
W=np.array([[.8,.0,.0,.0,.2],[.8,.2,0,0,0],[.2,0,.7,0,.1],[.1,0,.1,.7,.1],[.6,0,.2,0,.2]])
assert np.allclose(W.sum(axis=1),1)
@dataclass(frozen=True)
class Params:
    dependence:float=.45
    handoff:float=.55
    peer_transfer:float=.65
    learning:float=.25
    drift:float=.055
    continuous_review:float=.10
    renewal_review:float=.55
    external_correction:float=.035
    shock_start:float=.08
    shock_end:float=.50
    entrant_base:float=.04
    entrant_pressure:float=.17
    error_base:float=.03
    error_pressure:float=.12
    error_capture:float=.12
@dataclass(frozen=True)
class Policy:
    name:str
    terms:tuple
    mode:str
POL=[Policy("no_rotation",(1,)*5,"none")]
for T in (2,3,4,5,6,8):
    POL.extend([Policy(f"sync_{T}",(T,)*5,"sync"),Policy(f"stagger_{T}",(T,)*5,"stagger")])
POL += [Policy("offset_4",(4,)*5,"offset"),
        Policy("mixed_sync",(2,3,6,5,4),"sync"),
        Policy("mixed_offset",(2,3,6,5,4),"offset"),
        Policy("mixed_stagger",(2,3,6,5,4),"stagger")]
KEYS=("capture","errors","memory","system_high","memory_low","turnover","turnover_peak")
def pressures(n,years,p,seed):
    rng=np.random.default_rng(seed)
    z=np.zeros((years,n),bool)
    u=rng.random((years,n))
    for t in range(1,years):
        z[t]=np.where(z[t-1],u[t]>=p.shock_end,u[t]<p.shock_start)
    return z
def schedule(policy,n,years,phases=None):
    # Each staggered cohort exactly expires every term. Full renewal may occur
    # simultaneously or with fixed phases by branch. No expiration can be extended.
    T=np.array(policy.terms)
    k=T if policy.mode=="stagger" else np.ones(5,int)
    width=int(k.max()); j=np.arange(width)
    valid=j[None,:]<k[:,None]; weights=valid/k[:,None]
    phase=np.zeros((n,5),int) if phases is None else np.broadcast_to(phases,(n,5))
    offset=np.arange(5)%T if policy.mode=="offset" else np.zeros(5,int)
    masks=[]
    for t in range(years):
        # phase axis (n,5); broadcast to cohort axis
        due=(((t+phase[:,:,None]+offset[None,:,None]-j[None,None,:])%T[None,:,None])==0)&valid[None,:,:]
        if policy.mode=="none":due[:]=False
        masks.append(due)
    return weights,np.array(masks)
def simulate(policy,p,z,burn=60,initial=(.10,.18,.80),phases=None,record=False):
    years,n=z.shape
    weights,masks=schedule(policy,n,years,phases)
    q=np.full((n,*weights.shape),initial[0],float)
    m=np.full_like(q,initial[2])
    e=np.full((n,5),initial[1],float)
    history=[]; paths=[]; first=np.full(n,years+1,int)
    for t in range(years):
        mask=masks[t]
        qbar=(q*weights).sum(2); mbar=(m*weights).sum(2)
        r=(mask*weights).sum(2)
        press=z[t,:,None].astype(float)
        # Entrant's expectation combines external pressure, appointment dependence.
        base=p.entrant_base+p.entrant_pressure*press
        qnew=base+(1-base)*p.dependence*(qbar@W.T)
        # Old members transfer explicit records and, when retained, tacit knowledge.
        h=p.handoff+(1-p.handoff)*p.peer_transfer*(1-r)
        mnew=h*mbar
        q=np.where(mask,qnew[:,:,None],q)
        m=np.where(mask,mnew[:,:,None],m)
        # Within-term drift; independent audit applies to all, including control.
        drift=p.drift*(1+1.5*press)
        delta=p.external_correction*(1-.60*press)
        q=(q+(1-q)*drift[:,:,None])*(1-delta[:,:,None])
        m=m+p.learning*(1-m)
        qbar=(q*weights).sum(2); mbar=(m*weights).sum(2)
        # Accumulating unresolved error. Disagreement is NOT defined as error.
        add=p.error_base+p.error_pressure*press+p.error_capture*qbar
        review=p.continuous_review*(1-qbar[:,4:5])*(1-.50*press)
        repair=mbar*(review+p.renewal_review*r*(1-qnew))
        e=(e+(1-e)*add)*(1-np.minimum(repair,1))
        a=np.column_stack([qbar.mean(1),e.mean(1),mbar.mean(1),
             ((qbar>=.50).sum(1)>=3), (mbar.min(1)<.60),r.mean(1)])
        if t>=burn:history.append(a)
        if record:paths.append(a.mean(0))
        # A pre-set composite recovery criterion, first visit not permanent.
        ok=(a[:,0]<=.22)&(a[:,1]<=.25)&(a[:,2]>=.70)
        first[(first==years+1)&ok]=t+1
        assert np.all((a[:,:3]>=-1e-12)&(a[:,:3]<=1+1e-12))
    H=np.array(history); M=H.mean(0)
    M=np.column_stack([M,H[:,:,5].max(0)])
    row={k:float(M[:,j].mean()) for j,k in enumerate(KEYS)}
    row["recovered_10"]=float((first<=10).mean())
    row["recovered_20"]=float((first<=20).mean())
    return row,M,np.array(paths)
def write_csv(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def test():
    # Coverage and comparable time-integrated volume; 120 divisible by all terms.
    for pol in POL:
        w,m=schedule(pol,1,120)
        r=(m*w).sum(3)
        desired=np.zeros(5) if pol.mode=="none" else 1/np.array(pol.terms)
        assert np.allclose(r.mean((0,1)),desired)
        if pol.mode=="stagger":assert np.allclose(r[:,0,:],desired)
    # Zero drift, corruption, and errors: pristine state remains pristine.
    p=Params(drift=0,entrant_base=0,entrant_pressure=0,dependence=0,handoff=1,error_base=0,error_pressure=0,error_capture=0)
    row,_,_=simulate(POL[-1],p,np.zeros((10,3),bool),burn=0,initial=(0,0,1))
    assert row["capture"]==0 and row["errors"]==0 and abs(row["memory"]-1)<1e-12
    # With no replacements the old-candidate risk cannot affect the personnel stock.
    p=Params()
    a,_,_=simulate(POL[0],p,np.zeros((10,3),bool),burn=0)
    b,_,_=simulate(POL[0],replace(p,dependence=0),np.zeros((10,3),bool),burn=0)
    assert all(abs(a[k]-b[k])<1e-12 for k in KEYS)
def main():
    test()
    p=Params()
    z=pressures(768,180,p,20261216)
    baseline=[]; runs={}; trajectories=[]
    for pol in POL:
        row,M,paths=simulate(pol,p,z,record=True)
        runs[pol.name]=M
        baseline.append(dict(policy=pol.name,terms=";".join(map(str,pol.terms)),mode=pol.mode,**{k:row[k] for k in KEYS},
               **{k+"_se":float(M[:,i].std(ddof=1)/np.sqrt(len(M))) for i,k in enumerate(KEYS)}))
        trajectories.extend(dict(policy=pol.name,year=t+1,**{k:float(v) for k,v in zip(KEYS,vals)}) for t,vals in enumerate(paths))
    write_csv("baseline.csv",baseline);write_csv("trajectories.csv",trajectories)
    pairs=[]
    for T in (2,3,4,5,6,8):
        delta=runs[f"stagger_{T}"]-runs[f"sync_{T}"]
        pairs.append(dict(term=T,**{k:float(delta[:,i].mean()) for i,k in enumerate(KEYS)},**{k+"_se":float(delta[:,i].std(ddof=1)/np.sqrt(len(delta))) for i,k in enumerate(KEYS)}))
    write_csv("paired_differences.csv",pairs)
    # Severe initial crisis with normal external pressure thereafter.
    # Vary starting calendar phase over 120 values, equally weighted.
    recovery=[]; rec_paths=[]
    for pol in POL:
        phases=np.repeat(np.arange(120)[:,None],5,axis=1)
        row,_,path=simulate(pol,p,np.zeros((24,120),bool),burn=0,initial=(.75,.70,.55),phases=phases,record=True)
        recovery.append(dict(policy=pol.name,recovered_10=row["recovered_10"],recovered_20=row["recovered_20"],capture_y10=path[9,0],error_y10=path[9,1],memory_y10=path[9,2]))
        rec_paths.extend(dict(policy=pol.name,year=t+1,capture=v[0],errors=v[1],memory=v[2]) for t,v in enumerate(path))
    write_csv("recovery.csv",recovery);write_csv("recovery_paths.csv",rec_paths)
    # Matched factor grid plus alternative assumptions about usefulness of retained peers.
    sens=[]; select=[x for x in POL if x.name in ("no_rotation","sync_4","offset_4","stagger_2","stagger_4","stagger_6","mixed_stagger")]
    for idx,(dep,hand,rev,peer) in enumerate(product((.15,.45,.80),(.20,.55,.85),(.04,.10,.25),(0,.65))):
        pp=replace(p,dependence=dep,handoff=hand,continuous_review=rev,peer_transfer=peer)
        zz=pressures(96,180,pp,20261217)
        for pol in select:
            row,_,_=simulate(pol,pp,zz)
            sens.append(dict(scenario=idx,dependence=dep,handoff=hand,review=rev,peer_transfer=peer,policy=pol.name,**{k:row[k] for k in KEYS}))
    write_csv("sensitivity.csv",sens)
    # Other adverse conditions, including circular appointments and external pressure.
    stresses=[("base",p),("persistent_pressure",replace(p,shock_start=.20,shock_end=.15)),("weak_correction",replace(p,external_correction=0,continuous_review=.02,renewal_review=.15)),
      ("inherited_dependence",replace(p,dependence=.95,entrant_base=.12)),("lost_memory",replace(p,handoff=.05,peer_transfer=0,learning=.10)),("no_service_drift",replace(p,drift=0)),("no_renewal_review",replace(p,renewal_review=0)),("complete_handoff",replace(p,handoff=1))]
    stress=[]
    for name,pp in stresses:
        zz=pressures(256,180,pp,20261218)
        for pol in select:
            row,_,_=simulate(pol,pp,zz)
            stress.append(dict(scenario=name,policy=pol.name,**{k:row[k] for k in KEYS}))
    write_csv("stress.csv",stress)
    # Hold total renewal intensity fixed; permute the same five term lengths.
    permutation_rows=[]
    zz=pressures(192,180,p,20261219)
    for terms in permutations((2,3,4,5,6)):
        pol=Policy("assignment",terms,"stagger")
        row,_,_=simulate(pol,p,zz)
        permutation_rows.append(dict(**{k:v for k,v in zip(BRANCHES,terms)},**{k:row[k] for k in KEYS}))
    write_csv("assignments.csv",permutation_rows)
    (OUT/"parameters.json").write_text(json.dumps(dict(parameters=asdict(p),policies=[asdict(pol) for pol in POL],baseline_n=768,years=180,burn=60,sensitivity_n=96,sensitivity_scenarios=54,stress_n=256,assignment_n=192,assignment_scenarios=120,seeds=[20261216,20261217,20261218,20261219]),indent=2))
    print("Tests: calendar, invariants and zero replacement passed.")
    print("BASELINE")
    for r in baseline:print(r["policy"],*[round(r[k],4) for k in KEYS])
    print("RECOVERY")
    for r in recovery:print(r["policy"],round(r["recovered_10"],3),round(r["recovered_20"],3),round(r["capture_y10"],3),round(r["error_y10"],3),round(r["memory_y10"],3))
    print("Sensitivity scenarios:",len(sens)//len(select),"rows",len(sens),"stress",len(stress),"assignments",len(permutation_rows),flush=True)
if __name__=="__main__":main()
