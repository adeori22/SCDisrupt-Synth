"""Illustrative budget-constrained source-identity verification study.
Synthetic votes and source labels; successful checks are idealized, not crypto.
"""
import argparse,csv,sys,json
from dataclasses import replace
from pathlib import Path
from itertools import product
from random import Random
from statistics import mean
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"governance/src"))
from governance_lab import Case,decide
SEEDS=range(3000,3020)
BUDGETS=(.1,.3)
RESOLUTION=(.5,.9)
SPOOF=(0.,.5,1.)
POLICIES=("majority","unanimity","evidence_aware","random_audit","risk_priority_audit")
def cases(seed,spoof,n=600):
    rng=Random(seed)
    for i in range(n):
        truth=rng.random()<.5;high=rng.random()<.55;linked=rng.random()<.9
        def vote():return 0 if rng.random()<.04 else (1 if truth!=(rng.random()<.18) else -1)
        v1=vote();v2=v1 if linked else vote();v3=vote()
        mask=rng.random();prov=rng.random()<.9;human=truth!=(rng.random()<.25)
        # Draw all random variates regardless of the spoof rate for pairing.
        hidden=("A","A" if linked else "B","C")
        observed=("A","B" if linked and mask<spoof else hidden[1],"C")
        yield Case(truth,(v1,v2,v3),observed,prov,high,human),hidden,rng.random(),rng.random()
def audited_indices(data,budget,policy):
    # Same exact finite budget. Priority uses only observable eligibility and risk,
    # not labels, true group identity or simulated verification outcomes.
    count=int(len(data)*budget)
    if policy=="random_audit":rank=sorted(range(len(data)),key=lambda i:data[i][2])
    elif policy=="risk_priority_audit":
        rank=sorted(range(len(data)),key=lambda i:(not (sum(v==1 for v in data[i][0].votes)>=2 and data[i][0].provenance and len({g for v,g in zip(data[i][0].votes,data[i][0].groups) if v==1})>=2),not data[i][0].high_risk,data[i][2]))
    else:return set()
    return set(rank[:count])
def evaluate(data,budget,resolution,policy):
    selected=audited_indices(data,budget,policy);n=len(data)
    fa=fd=defer=review=checks=unresolved=0;pos=sum(c.truth for c,*_ in data);neg=n-pos
    for i,(c,hidden,_,u) in enumerate(data):
        if i in selected:
            checks+=1
            if u>=resolution:action,rv="defer",False;unresolved+=1
            else:action,rv=decide(replace(c,groups=hidden),"evidence_aware")
        else:action,rv=decide(c,"evidence_aware" if policy.endswith("_audit") else policy)
        fa+=action=="approve" and not c.truth;fd+=action=="deny" and c.truth;defer+=action=="defer";review+=rv
    return dict(negative_truth=neg,positive_truth=pos,false_approval=fa,false_denial=fd,defer=defer,review=review,checks=checks,unresolved_checks=unresolved,
      false_approval_rate=fa/neg,false_denial_rate=fd/pos,defer_rate=defer/n,review_rate=review/n,check_rate=checks/n,
      illustrative_cost=(20*fa+2*fd+defer+.25*review+.5*checks)/n)
def bootstrap(values):
    rng=Random(271828);n=len(values)
    x=sorted(mean(rng.choices(values,k=n)) for _ in range(1500))
    return x[37],x[1462]
def save(p,rows):
    with p.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");writer.writeheader();writer.writerows(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path(__file__).parent/"results");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for seed,spoof in product(SEEDS,SPOOF):
        data=list(cases(seed,spoof))
        for budget,resolution,policy in product(BUDGETS,RESOLUTION,POLICIES):
            rows.append(dict(seed=seed,spoof=spoof,budget=budget,resolution=resolution,policy=policy,**evaluate(data,budget,resolution,policy)))
    summary=[]
    for spoof,budget,resolution,policy in product(SPOOF,BUDGETS,RESOLUTION,POLICIES):
        rs=[r for r in rows if (r["spoof"],r["budget"],r["resolution"],r["policy"])==(spoof,budget,resolution,policy)]
        baseline={r["seed"]:r for r in rows if (r["spoof"],r["budget"],r["resolution"],r["policy"])==(spoof,budget,resolution,"evidence_aware")}
        diffs=[r["false_approval_rate"]-baseline[r["seed"]]["false_approval_rate"] for r in rs];lo,hi=bootstrap(diffs)
        summary.append(dict(spoof=spoof,budget=budget,resolution=resolution,policy=policy,seeds=len(rs),
           **{k:mean(r[k] for r in rs) for k in ("false_approval_rate","false_denial_rate","defer_rate","review_rate","check_rate","illustrative_cost")},
           paired_false_approval_diff=mean(diffs),bootstrap_low=lo,bootstrap_high=hi))
    save(a.out/"governance_audit_seed.csv",rows);save(a.out/"governance_audit_summary.csv",summary)
    (a.out/"governance_design.json").write_text(json.dumps({"seeds":list(SEEDS),"n_per_seed":600,"spoof_conditions":list(SPOOF),"budgets":list(BUDGETS),"resolutions":list(RESOLUTION),"policies":list(POLICIES),"scenario_case_records":20*3*600,"policy_case_evaluations":20*3*2*2*5*600,"common_random_numbers":True,"scope":"One fixed high-correlation regime; synthetic idealized checks, not security proof. Unresolved checks defer. Repeated seeds across conditions paired; intervals exploratory, no multiplicity adjustment."},indent=2)+"\n")
    print(f"{len(rows)} seed-policy rows; {len(summary)} sensitivity cells")
if __name__=="__main__":main()
