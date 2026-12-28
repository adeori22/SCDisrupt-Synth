"""Run synthetic and historical demand-proxy benchmarks; no external dependencies."""
from pathlib import Path
import sys,json,csv,hashlib,argparse,statistics,platform
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'supplychain/src'),str(ROOT/'governance/src')]
import supplychain_lab as s
import governance_lab as g
def mean(rows,key):return statistics.mean(r[key] for r in rows if r[key] is not None)
def write_csv(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'results');p.add_argument('--data-dir',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    sr=[];gr=[]
    for scenario in s.SCENARIOS:
        for seed in range(30):
            for r in s.rolling_test(s.synthetic(scenario,seed),108,12):
                sr.append({'scenario':scenario,'seed':seed,**r})
    for scenario in g.SCENARIOS:
        for seed in range(30):
            cases=list(g.cases(scenario,seed))
            for policy in g.POLICIES:gr.append({'scenario':scenario,'seed':seed,'policy':policy,**g.evaluate(cases,policy)})
    write_csv(a.out/'supplychain_seed_results.csv',sr);write_csv(a.out/'governance_seed_results.csv',gr)
    ss=[];gs=[]
    for scenario in s.SCENARIOS:
        rows=[r for r in sr if r['scenario']==scenario]
        baseline={r['seed']:r['mean_loss'] for r in rows if r['policy']=='seasonal_naive'}
        for policy in s.POLICIES:
            sub=[r for r in rows if r['policy']==policy]
            diff=[r['mean_loss']-baseline[r['seed']] for r in sub]
            ss.append({'scenario':scenario,'policy':policy,'seeds':len(sub),'mean_loss':mean(sub,'mean_loss'),'mean_absolute_error':mean(sub,'mean_absolute_error'),'fill_rate':mean(sub,'fill_rate'),'mean_loss_diff_vs_seasonal_naive':statistics.mean(diff),'paired_bootstrap_low':s.paired_bootstrap(diff)[0],'paired_bootstrap_high':s.paired_bootstrap(diff)[1]})
    for scenario in g.SCENARIOS:
        for policy in g.POLICIES:
            sub=[r for r in gr if r['scenario']==scenario and r['policy']==policy]
            gs.append({'scenario':scenario,'policy':policy,'seeds':len(sub),**{k:mean(sub,k) for k in ('false_approval_rate','false_denial_rate','defer_rate','review_rate','coverage')}})
    write_csv(a.out/'supplychain_summary.csv',ss);write_csv(a.out/'governance_summary.csv',gs)
    datasets=[];public=[]
    for name,period,train,blob in [('AirPassengers',12,108,'ebb4c40463f510a3fda99b1e2648d70ad95079b4'),('UKgas',4,80,'968d4e1f4d16f2ed659f5ce666d74533f050102d')]:
        if not a.data_dir:continue
        path=a.data_dir/(name+'.csv');b=path.read_bytes()
        assert hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()==blob, "source revision differs"
        with path.open() as f:values=[float(r['value']) for r in csv.DictReader(f)]
        datasets.append(dict(dataset=name,observations=len(values),train_periods=train,test_periods=len(values)-train,git_blob=blob,sha256=hashlib.sha256(b).hexdigest()))
        public.extend({'dataset':name,**x} for x in s.rolling_test(values,train,period))
    if public:write_csv(a.out/'historical_proxy_results.csv',public)
    (a.out/'run_metadata.json').write_text(json.dumps({'python':platform.python_version(),'synthetic_seeds':30,'supplychain_scenarios':list(s.SCENARIOS),'governance_scenarios':list(g.SCENARIOS),'governance_cases':30*6*500,'historical_datasets':datasets,'loss':'fictional overage 1, underage 4; not measured business cost','limitations':'historical observations are demand proxies, not operational stock levels; simulated governance cases do not verify actual blockchain security; no causal or novelty claim'},indent=2)+'\n')
    print(f'{len(sr)} supply-chain rows, {len(gr)} governance rows, {len(public)} historical proxy comparisons')
if __name__=='__main__':main()
