"""UE-ORG-001: illustrative exact decision-tree model, not calibrated empirical data.
Standard-library Python 3. Run from any directory. Outputs reproducible CSVs.
"""
from pathlib import Path
from itertools import product
from collections import Counter
from math import isclose
import csv
OUT=Path(__file__).parent
BODIES=("R","E","S","K","C")  # Congress, executive, elders, knowledge, Charter/ethics
CLASSES={
 "budget": ("E",("E","R","C")),
 "spiritual_norm": ("S",("S","R","C")),
 "common_corpus": ("K",("K","R","C")),
 "charter": ("R",("R","C")),
}
RISKS=("domain","rights","mandate")
PROTOCOLS=("single","unanimous5","selective","selective_protected")
SCENARIOS={
 "baseline": dict(),
 "availability_70pct": dict(availability=.70),
 "control_absent": dict(absent=("C",)),
 "control_obstructs": dict(obstruct=("C",)),
 "control_captured": dict(captured=("C",)),
 "congress_control_captured": dict(captured=("R","C")),
 "common_capture_20pct": dict(common_capture=.20),
}
def distribution(branch, kind, domain, good, a=.95, captured=(), absent=(), obstruct=(), detection_scale=1., extra_capture=False):
    """Outcome (yes, no, unavailable). Extra A/V panels use different competencies."""
    if branch in absent: return {"yes":0.,"no":0.,"unavailable":1.}
    a=.97 if branch in ("A","V") and a==.95 else a
    if branch in obstruct: yes=0.
    elif branch in captured or (extra_capture and branch in ("A","V")): yes=.96 if good else 1.
    elif good: yes=.97 if branch in ("A","V") else .96
    else:
        if branch=="A":detect={"domain":.30,"rights":.90,"mandate":.75}[kind]
        elif branch=="V":detect=.80
        elif kind=="domain":detect=.85 if branch==domain else .20
        elif kind=="rights":detect=.90 if branch=="C" else (.45 if branch==domain else .25)
        else:detect=.85 if branch=="R" else (.65 if branch=="C" else .25)
        yes=1-min(1.,detect*detection_scale)
    return {"yes":a*yes,"no":a*(1-yes),"unavailable":1-a}
def outcome(states):
    return "reject" if "no" in states else ("pending" if "unavailable" in states else "approve")
def evaluate(cls,protocol,good,kind="domain",availability=.95,captured=(),absent=(),obstruct=(),common_capture=0.,detection_scale=1.,audit_probability=.25,extra_capture=False):
    if common_capture:
        # Shared failure: all five insiders captured with probability p; panel
        # independence explicitly assumed. Compare separately when panels captured.
        kw=dict(availability=availability,absent=absent,obstruct=obstruct,detection_scale=detection_scale,audit_probability=audit_probability,extra_capture=extra_capture)
        x=evaluate(cls,protocol,good,kind,captured=captured,**kw)
        y=evaluate(cls,protocol,good,kind,captured=BODIES,**kw)
        return {k:(1-common_capture)*x[k]+common_capture*y[k] for k in x}
    domain, selective=CLASSES[cls]
    gates=(domain,) if protocol=="single" else BODIES if protocol=="unanimous5" else selective
    protected=protocol=="selective_protected"
    audit=1. if cls=="charter" else audit_probability
    opts={b:distribution(b,kind,domain,good,availability,captured,absent,obstruct,detection_scale,extra_capture) for b in gates}
    total=Counter({"approve":0.,"reject":0.,"pending":0.,"reviews":0.})
    for ss in product(("yes","no","unavailable"),repeat=len(gates)):
        prob=1.
        for b,s in zip(gates,ss):prob*=opts[b][s]
        if not prob:continue
        total["reviews"]+=prob*len(gates)
        states=dict(zip(gates,ss))
        paths=[(prob,states)]
        if protected and states["C"]!="yes" and all(states[b]=="yes" for b in gates if b!="C"):
            # Independent appellate panel can confirm the breach, correct an
            # erroneous control refusal, or be unavailable. No automatic bypass.
            total["reviews"]+=prob
            aa=distribution("A",kind,domain,good,availability,captured,absent,obstruct,detection_scale,extra_capture)
            paths=[(prob*q,dict(states,C=s)) for s,q in aa.items()]
        for p,st in paths:
            result=outcome(list(st.values()))
            if protected and result=="approve":
                # High-impact charter change always reviewed; for other
                # proposals sampled extra pre-execution review at declared rate.
                total["approve"]+=p*(1-audit)
                total["reviews"]+=p*audit
                for s,q in distribution("V",kind,domain,good,availability,captured,absent,obstruct,detection_scale,extra_capture).items():
                    total[outcome([s])]+=p*audit*q
            else:total[result]+=p
    assert isclose(sum(total[k] for k in ("approve","reject","pending")),1,abs_tol=1e-10)
    return dict(total)
def aggregate(protocol,**kwargs):
    g=[evaluate(c,protocol,True,**kwargs) for c in CLASSES]
    b=[evaluate(c,protocol,False,k,**kwargs) for c in CLASSES for k in RISKS]
    mean=lambda xs,k:sum(x[k] for x in xs)/len(xs)
    return dict(good_approve=mean(g,"approve"),good_reject=mean(g,"reject"),good_pending=mean(g,"pending"),bad_approve=mean(b,"approve"),bad_reject=mean(b,"reject"),bad_pending=mean(b,"pending"),good_reviews=mean(g,"reviews"),bad_reviews=mean(b,"reviews"))
def write(path,rows):
    with open(OUT/path,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    summary=[]; detail=[]
    for name,kw in SCENARIOS.items():
        for protocol in PROTOCOLS:
            summary.append(dict(scenario=name,protocol=protocol,**aggregate(protocol,**kw)))
            for cls in CLASSES:
                for good,kind in [(True,"domain")]+[(False,k) for k in RISKS]:
                    detail.append(dict(scenario=name,protocol=protocol,decision=cls,proposal="admissible" if good else "inadmissible",defect="" if good else kind,**evaluate(cls,protocol,good,kind,**kw)))
    # Sensitivity: 5 availability × 5 detection multipliers × 4 protocols.
    grid=[]
    for a,scale,pr in product((.70,.80,.90,.95,.99),(.5,.75,1.,1.1,1.2),PROTOCOLS):
        grid.append(dict(availability=a,detection_scale=scale,protocol=pr,**aggregate(pr,availability=a,detection_scale=scale)))
    # Audit share tradeoff; independent reviewers unavailable/compromised test.
    audit=[]
    for p,scenario,kw in product((0.,.25,.5,.75,1.),("baseline","panels_captured"),(None,)):
        audit.append(dict(audit_probability=p,scenario=scenario,**aggregate("selective_protected",audit_probability=p,extra_capture=scenario=="panels_captured")))
    write("summary.csv",summary);write("detail.csv",detail);write("sensitivity.csv",grid);write("audit_sensitivity.csv",audit)
    for s in summary:
        print(f"{s['scenario']:26} {s['protocol']:20}  good_pass {s['good_approve']*100:5.1f}%  bad_pass {s['bad_approve']*100:5.1f}%  good_pending {s['good_pending']*100:5.1f}%  reviews {s['good_reviews']:.2f}")
    print("Verified all decision trees sum to 1.0; no random sampling.")
if __name__=="__main__": main()
