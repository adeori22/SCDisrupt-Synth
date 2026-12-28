"""Prospective sensitivity study; no paper replication or employer data."""
import csv, hashlib, json, sys
from pathlib import Path
from random import Random
from statistics import mean
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'supplychain/src'),str(ROOT/'governance/src')]
import supplychain_lab as s
import governance_lab as g
SEEDS=range(1000,1020)
RATIOS=(1,2,4,8)
def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def adaptive(h,period,ratio):
    # Evaluate candidate policies exclusively on 12 most recent observed periods.
    start=max(period,len(h)-12)
    winner=min(s.POLICIES,key=lambda p: (mean(s.cost(s.decision(h[:i],p,period,1,ratio),h[i],1,ratio) for i in range(start,len(h))),s.POLICIES.index(p)))
    return s.decision(h,winner,period,1,ratio)
def supply():
    rows=[]
    for regime,seed,ratio in product(s.SCENARIOS,SEEDS,RATIOS):
        values=s.synthetic(regime,seed)
        # Precompute predictions on observed prefixes (including inner selection window).
        preds={p:{t:s.decision(values[:t],p,12,1,ratio) for t in range(96,144)} for p in s.POLICIES}
        losses={p:{t:s.cost(q,values[t],1,ratio) for t,q in seq.items()} for p,seq in preds.items()}
        for p in (*s.POLICIES,'rolling_selector'):
            costs=[];short=0;over=0
            for t in range(108,len(values)):
                winner=min(s.POLICIES,key=lambda method:(mean(losses[method][i] for i in range(t-12,t)),s.POLICIES.index(method))) if p=='rolling_selector' else p
                q=preds[winner][t]
                d=values[t];costs.append(s.cost(q,d,1,ratio));short+=max(0,d-q);over+=max(0,q-d)
            rows.append(dict(scenario=regime,seed=seed,shortage_ratio=ratio,policy=p,periods=len(costs),loss=mean(costs),fill_rate=1-short/sum(values[108:]) if sum(values[108:]) else 1,mean_overage=over/len(costs)))
    return rows
def governance_cases(seed,correlation,spoof,review_error,n=400):
    rng=Random(seed)
    for _ in range(n):
        truth=rng.random()<.5;high=rng.random()<.55;linked=rng.random()<correlation
        def vote():return 0 if rng.random()<.04 else (1 if truth!=(rng.random()<.18) else -1)
        v1=vote();v2=v1 if linked else vote();v3=vote()
        # Spoofing masks actual shared sources in observed labels. Random provenance indicator.
        group2='B' if not linked or rng.random()<spoof else 'A'
        yield g.Case(truth,(v1,v2,v3),('A',group2,'C'),rng.random()<.9,high,truth!=(rng.random()<review_error))
def governance():
    rows=[]
    for corr,spoof,error,seed in product((0,.5,.9),(0,.5,1),(.05,.25,.45),SEEDS):
        cases=list(governance_cases(seed,corr,spoof,error))
        for p in g.POLICIES:
            d=g.evaluate(cases,p)
            # Hypothetical per-case operational penalties, not observed losses.
            rows.append(dict(correlation=corr,spoof_rate=spoof,review_error=error,seed=seed,policy=p,**d,
                cost_low=(5*d['false_approval']+2*d['false_denial']+d['defer_positive']+d['defer_negative']+.25*d['reviews'])/d['cases'],
                cost_high=(20*d['false_approval']+2*d['false_denial']+d['defer_positive']+d['defer_negative']+.25*d['reviews'])/d['cases']))
    return rows
def summary(rows,keys,metrics):
    groups={}
    for r in rows:groups.setdefault(tuple(r[k] for k in keys),[]).append(r)
    return [dict(zip(keys,key),seeds=len(group),**{m:mean(r[m] for r in group) for m in metrics}) for key,group in groups.items()]
def main():
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=Path(__file__).parent/'results');a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    sr=supply();gr=governance()
    ss=summary(sr,('scenario','shortage_ratio','policy'),('loss','fill_rate','mean_overage'))
    gs=summary(gr,('correlation','spoof_rate','review_error','policy'),('false_approval_rate','false_denial_rate','defer_rate','review_rate','cost_low','cost_high'))
    for name,rows in [('supply_seed',sr),('governance_seed',gr),('supply_summary',ss),('governance_summary',gs)]:save(a.out/(name+'.csv'),rows)
    (a.out/'metadata.json').write_text(json.dumps(dict(seeds=list(SEEDS),supply_series=120,supply_policy_periods=120*4*7*36,governance_cases=27*20*400,governance_policy_evaluations=27*20*400*5,notes='Synthetic simulations; shared cases and repeated cost ratios are not distinct observations. No field impact or originality claim.'),indent=2)+'\n')
    print(len(sr),len(gr),len(ss),len(gs))
if __name__=='__main__':main()
