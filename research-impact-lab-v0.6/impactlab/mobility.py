"""Observed rental-volume forecasting; planning proxies are hypothetical."""
from pathlib import Path
import hashlib,math
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
SHA="a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be"
COLS=["dteday","cnt","casual","registered","holiday","workingday","temp","hum","windspeed","weathersit"]
FEATURES=["lag1","lag7","lag14","mean7","mean28","std7","temp_prev","hum_prev","wind_prev","weather_prev","weekday_sin","weekday_cos","year_sin","year_cos","holiday","workingday","trend"]
def ingest(path,verify=True):
    p=Path(path)
    if verify and hashlib.sha256(p.read_bytes()).hexdigest()!=SHA:raise ValueError("pinned snapshot mismatch")
    x=pd.read_csv(p)
    if not set(COLS).issubset(x.columns):raise ValueError("missing required columns")
    x=x[COLS].copy();x.dteday=pd.to_datetime(x.dteday,format="%Y-%m-%d",errors="raise")
    if x.empty or x.dteday.duplicated().any() or not x.dteday.equals(pd.Series(pd.date_range(x.dteday.iloc[0],periods=len(x),freq="D"))):raise ValueError("nonconsecutive daily dates")
    for c in COLS[1:]:x[c]=pd.to_numeric(x[c],errors="raise")
    if not np.isfinite(x[COLS[1:]].to_numpy()).all() or (x[["cnt","casual","registered"]]<0).any().any() or not (x.cnt==x.casual+x.registered).all():raise ValueError("invalid counts or features")
    if not x.holiday.isin([0,1]).all() or not x.workingday.isin([0,1]).all():raise ValueError("invalid calendar")
    return x
def features(x):
    f=pd.DataFrame({"date":x.dteday,"y":x.cnt,"holiday":x.holiday,"workingday":x.workingday})
    for n in (1,7,14):f[f"lag{n}"]=x.cnt.shift(n)
    for n in (7,28):f[f"mean{n}"]=x.cnt.shift(1).rolling(n).mean()
    f["std7"]=x.cnt.shift(1).rolling(7).std()
    for out,src in [("temp_prev","temp"),("hum_prev","hum"),("wind_prev","windspeed"),("weather_prev","weathersit")]:f[out]=x[src].shift(1)
    f["weekday_sin"]=np.sin(2*np.pi*x.dteday.dt.dayofweek/7);f["weekday_cos"]=np.cos(2*np.pi*x.dteday.dt.dayofweek/7)
    f["year_sin"]=np.sin(2*np.pi*x.dteday.dt.dayofyear/365.25);f["year_cos"]=np.cos(2*np.pi*x.dteday.dt.dayofyear/365.25)
    f["trend"]=(x.dteday-x.dteday.min()).dt.days
    return f.dropna().reset_index(drop=True)
def split(f):
    return f[f.date<"2012-01-01"],f[(f.date>="2012-01-01")&(f.date<"2012-07-01")],f[f.date>="2012-07-01"]
def fit_predict(x):
    f=features(x);tr,cal,te=split(f)
    if min(map(len,(tr,cal,te)))<30:raise ValueError("insufficient chronological data")
    models={"ridge":make_pipeline(StandardScaler(),Ridge(alpha=10)),"gradient boosting":HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=15,min_samples_leaf=20,random_state=31)}
    for m in models.values():m.fit(tr[FEATURES],np.log1p(tr.y))
    rows=[]
    for label,z in [("calibration",cal),("test",te)]:
        p={"yesterday":z.lag1.to_numpy(),"last week":z.lag7.to_numpy(),"28-day mean":z.mean28.to_numpy()}
        p.update({k:np.clip(np.expm1(m.predict(z[FEATURES])),0,None) for k,m in models.items()})
        for k,v in p.items():rows.append(pd.DataFrame({"date":z.date,"period":label,"model":k,"actual":z.y,"prediction":v}))
    return pd.concat(rows,ignore_index=True),{"train_rows":len(tr),"calibration_rows":len(cal),"test_rows":len(te),"raw_rows":len(x)}
def block_interval(delta,block=14,reps=3000,seed=63):
    d=np.asarray(delta,float)
    if not len(d) or block<1:raise ValueError("invalid block")
    rng=np.random.default_rng(seed);n=len(d);starts=rng.integers(0,n,(reps,math.ceil(n/block)))
    ix=(starts[:,:,None]+np.arange(block))%n
    means=d[ix.reshape(reps,-1)[:,:n]].mean(axis=1)
    return float(np.quantile(means,.025)),float(np.quantile(means,.975))
def analyze(x):
    d,meta=fit_predict(x);cal=d[d.period=="calibration"];te=d[d.period=="test"].copy()
    summaries=[];pairs=[];costrows=[]
    baseline=te[te.model=="last week"].sort_values("date")
    for name,g in te.groupby("model"):
        g=g.sort_values("date");c=cal[cal.model==name]
        err=g.actual.to_numpy()-g.prediction.to_numpy()
        residual=c.actual.to_numpy()-c.prediction.to_numpy()
        a=np.sort(np.abs(residual));r=a[min(len(a),math.ceil((len(a)+1)*.90))-1]
        summaries.append(dict(model=name,n=len(g),mae=np.abs(err).mean(),rmse=np.sqrt(np.mean(err**2)),wape=np.abs(err).sum()/g.actual.sum(),coverage=(np.abs(err)<=r).mean(),calibration_radius=r))
        diff=np.abs(baseline.actual.to_numpy()-baseline.prediction.to_numpy())-np.abs(err)
        lo,hi=block_interval(diff);pairs.append(dict(model=name,baseline="last week",mae_reduction=diff.mean(),p025=lo,p975=hi,block_days=14))
        # One-day rental-volume capacity proxy, not physical bikes or actual cost.
        for sc in (1.,2.,4.):
            alpha=sc/(sc+1)
            buffer=float(np.quantile(residual,alpha,method="higher"))
            plan=np.maximum(0,np.ceil(g.prediction.to_numpy()+buffer))
            shortage=np.maximum(g.actual.to_numpy()-plan,0);excess=np.maximum(plan-g.actual.to_numpy(),0)
            costrows.append(dict(model=name,shortage_weight=sc,excess_weight=1,n=len(g),buffer=buffer,mean_proxy_cost=(sc*shortage+excess).mean(),mean_shortfall=shortage.mean(),mean_unused=excess.mean(),shortfall_rate=(shortage>0).mean()))
    return pd.DataFrame(summaries),pd.DataFrame(pairs),pd.DataFrame(costrows),meta
