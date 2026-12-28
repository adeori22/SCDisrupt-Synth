"""Retrospective decision-loss audit: revised aggregate retail sales, not SKU inventory."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
RATIOS=(1,3,9)
METHODS=("last","forecast_quantile36","forecast_quantile60","historical_growth36","ridge_quantile36")
def load(path):
    rows=list(csv.DictReader(Path(path).open()))
    dates=[r["date"] for r in rows]; y=np.array([float(r["sales_million_usd"]) for r in rows])
    ix=[int(d[:4])*12+int(d[5:7]) for d in dates]
    if not np.all(np.isfinite(y)&(y>0)) or any(b-a!=1 for a,b in zip(ix,ix[1:])): raise ValueError("positive consecutive months required")
    return dates,y
def ridge_fit(prefix):
    d=np.diff(np.log(prefix))
    # Predict log growth using previous 1, 3 and 12-month means; all training labels observed.
    X=np.array([[d[i-1],d[i-3:i].mean(),d[i-12:i].mean()] for i in range(max(12,len(d)-120),len(d))])
    Y=d[max(12,len(d)-120):]
    mu=X.mean(0); sd=np.maximum(X.std(0),1e-9); Z=(X-mu)/sd
    b=np.linalg.solve(Z.T@Z+10*np.eye(3),Z.T@(Y-Y.mean()))
    z=(np.array([d[-1],d[-3:].mean(),d[-12:].mean()])-mu)/sd
    return prefix[-1]*np.exp(Y.mean()+z@b)
def loss(q,a,r): return max(q-a,0)+r*max(a-q,0)
def decisions(y):
    # Origin t sees y[:t+1]; retrospective snapshot includes revisions.
    ridge=np.array([np.nan]*len(y)); ridge_hist=[]; rec=[]
    for t in range(36,len(y)-1):
        ridge[t]=ridge_fit(y[:t+1])
        # Past residuals from predictions made before their target was observed.
        if t>36: ridge_hist.append(y[t]/ridge[t-1]-1)
        if t<120: continue
        growth=y[1:t+1]/y[:t]-1
        for r in RATIOS:
            tau=r/(r+1)
            q=lambda x: float(np.quantile(x,tau,method="higher"))
            policies={"last":y[t],"forecast_quantile36":y[t]*(1+q(growth[-36:])),
                "forecast_quantile60":y[t]*(1+q(growth[-60:])),
                "historical_growth36":y[t]*(1+q(growth[-36:]-np.median(growth[-36:]))+np.median(growth[-36:])),
                "ridge_quantile36":ridge[t]*(1+q(ridge_hist[-36:]))}
            # historical_growth36 is an algebraic equivalence negative control.
            for name,v in policies.items():
                a=y[t+1]; qty=float(max(v,0))
                rec.append(dict(target=t+1,origin=t,ratio=r,tau=tau,policy=name,q=qty,actual=float(a),loss=float(loss(qty,a,r)),
                    shortfall=float(max(a-qty,0)),excess=float(max(qty-a,0)),covered=int(qty>=a)))
    return rec
def summarize(dates,rows):
    segments={"evaluation_2017_2026":("2017-01-01","2027-01-01"),"2017_2019":("2017-01-01","2020-01-01"),"2020_2021":("2020-01-01","2022-01-01"),"2022_2026":("2022-01-01","2027-01-01")}
    result=[]
    for seg,(lo,hi) in segments.items():
        for r in RATIOS:
            for m in METHODS:
                subset=[x for x in rows if x["ratio"]==r and x["policy"]==m and lo<=dates[x["target"]]<hi]
                if not subset: continue
                base=[x for x in rows if x["ratio"]==r and x["policy"]=="last" and lo<=dates[x["target"]]<hi]
                denom=sum(x["actual"] for x in subset)
                value=sum(x["loss"] for x in subset)
                result.append(dict(segment=seg,ratio=r,policy=m,n=len(subset),weighted_proxy_loss_pct=100*value/denom,
                    relative_loss_vs_last_pct=100*(value/sum(x["loss"] for x in base)-1),
                    coverage_pct=100*sum(x["covered"] for x in subset)/len(subset),
                    shortfall_pct=100*sum(x["shortfall"] for x in subset)/denom,excess_pct=100*sum(x["excess"] for x in subset)/denom))
    return result
def write_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("--data",required=True);p.add_argument("--out",default="results");a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True);dates,y=load(a.data);rows=decisions(y)
    write_csv(out/"decision_metrics.csv",summarize(dates,rows))
    evalrows=[dict(date=dates[x["target"]],**x) for x in rows if dates[x["target"]]>="2017-01-01"]
    write_csv(out/"decision_predictions.csv",evalrows)
    (out/"decision_metadata.json").write_text(json.dumps({"sha256":hashlib.sha256(Path(a.data).read_bytes()).hexdigest(),"months":len(y),"date_range":[dates[0],dates[-1]],"evaluated_targets":len(set(x["target"] for x in evalrows)),"policy_target_ratio_rows":len(evalrows),"numpy":np.__version__,"scope":"revised aggregate retail revenue, hypothetical asymmetric loss, exploratory retrospective analysis, not realized costs"},indent=2)+"\n")
if __name__=="__main__":main()
