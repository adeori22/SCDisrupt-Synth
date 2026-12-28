"""Retrospective point-in-time-origin evaluation of revised monthly aggregate sales."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np

MODELS=("last","seasonal","drift12","mean3","ridge","adaptive")
HORIZONS=(1,3)
def load(path):
    with open(path,newline="") as f: rows=list(csv.DictReader(f))
    dates=[r["date"] for r in rows]; y=np.array([float(r["sales_million_usd"]) for r in rows])
    idx=[int(d[:4])*12+int(d[5:7]) for d in dates]
    if not all(b-a==1 for a,b in zip(idx,idx[1:])) or not np.all(np.isfinite(y)&(y>0)):
        raise ValueError("Expected positive consecutive monthly observations")
    return dates,y
def ridge(y,h):
    z=np.log(y); d=np.diff(z)
    # Direct log change target; training endpoint plus horizon must be observed.
    def feat(t): return np.r_[d[t-1],d[t-3:t].mean(),d[t-12:t].mean(),z[t]-z[t-12]]
    ends=range(max(12,len(y)-h-120),len(y)-h)
    X=np.array([feat(t) for t in ends]); Y=np.array([z[t+h]-z[t] for t in ends])
    mu=X.mean(0); sd=X.std(0); sd[sd<1e-10]=1
    X=(X-mu)/sd; ym=Y.mean()
    beta=np.linalg.solve(X.T@X+10*np.eye(X.shape[1]),X.T@(Y-ym))
    return float(np.exp(z[-1]+ym+((feat(len(y)-1)-mu)/sd)@beta))
def forecast(y,h):
    return {"last":float(y[-1]),"seasonal":float(y[-1+h-12]),"drift12":float(y[-1]+h*(y[-1]-y[-13])/12),"mean3":float(y[-3:].mean()),"ridge":ridge(y,h)}
def choose(history,origin):
    matured=[r for r in history if r["target_i"]<=origin][-24:]
    if len(matured)<12: return "last"
    return min(MODELS[:-1],key=lambda m:np.mean([abs(r["pred"][m]-r["actual"]) for r in matured]))
def run(dates,y):
    records=[]
    for h in HORIZONS:
        hist=[]
        for origin in range(120,len(y)-h):
            target=origin+h; p=forecast(y[:origin+1],h); selected=choose(hist,origin)
            p["adaptive"]=p[selected]
            r={"h":h,"origin_i":origin,"target_i":target,"actual":float(y[target]),"pred":p,"selected":selected}
            hist.append(r); records.append(r)
    return records
def segment(d):
    if d<"2012-01-01": return "development"
    if d<"2017-01-01": return "validation"
    if d<"2020-01-01": return "test_2017_2019"
    if d<"2022-01-01": return "test_2020_2021"
    return "test_2022_2026"
def summarize(dates,records):
    out=[]
    for h in HORIZONS:
        for seg in ("validation","test_all","test_2017_2019","test_2020_2021","test_2022_2026"):
            rows=[r for r in records if r["h"]==h and (segment(dates[r["target_i"]])==seg or (seg=="test_all" and dates[r["target_i"]]>="2017-01-01"))]
            a=np.array([r["actual"] for r in rows])
            for m in MODELS:
                p=np.array([r["pred"][m] for r in rows]); e=p-a
                out.append({"horizon":h,"segment":seg,"model":m,"n":len(a),"mae_million_usd":float(np.abs(e).mean()),"wape_pct":float(100*np.abs(e).sum()/a.sum()),"rmse_million_usd":float(np.sqrt(np.mean(e**2))),"bias_million_usd":float(e.mean())})
    return out
def save_csv(path,rows):
    with open(path,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    p=argparse.ArgumentParser();p.add_argument("--data",type=Path,default=Path(__file__).with_name("rsafs_2026-12-16.csv"));p.add_argument("--out",type=Path,default=Path("results"));args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True);dates,y=load(args.data); r=run(dates,y)
    save_csv(args.out/"metrics.csv",summarize(dates,r))
    save_csv(args.out/"forecasts.csv",[{"horizon":x["h"],"origin":dates[x["origin_i"]],"target":dates[x["target_i"]],"segment":segment(dates[x["target_i"]]),"actual":x["actual"],"adaptive_choice":x["selected"],**x["pred"]} for x in r if dates[x["target_i"]]>="2012-01-01"])
    meta={"source":"U.S. Census Bureau via FRED RSAFS; seasonally adjusted, nominal million USD","source_url":"https://fred.stlouisfed.org/data/RSAFS","source_update":"2026-12-16","retrieved":"2026-12-27 Pacific","start":dates[0],"end":dates[-1],"n":len(y),"input_sha256":hashlib.sha256(args.data.read_bytes()).hexdigest(),"numpy":np.__version__,"test_target_months":119,"scope":"Retrospective using revised series; not vintage data or original paper replication; no actual operational decision outcomes."}
    (args.out/"metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
if __name__=="__main__": main()
