"""Rolling-origin forecasting of aggregate observed retail sales; revised-vintage limitation."""
import hashlib, math
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
SERIES="MRTSSM44000USS"
SNAPSHOT_SHA="e5dbe8c27b60071bb5d25e8aab313f1ce023e81f974919ed1a67608f862e2111"
MODELS=("last month","last year","recent 12-month drift","ridge growth")
def ingest(path, verify_snapshot=False):
    path=Path(path)
    if verify_snapshot and hashlib.sha256(path.read_bytes()).hexdigest()!=SNAPSHOT_SHA:raise ValueError("snapshot checksum mismatch")
    d=pd.read_csv(path)
    if list(d.columns)!=["observation_date",SERIES]:raise ValueError("unexpected schema")
    dates=pd.to_datetime(d.observation_date,format="%Y-%m-%d",errors="raise")
    values=pd.to_numeric(d[SERIES],errors="raise").to_numpy(float)
    if not len(d) or dates.duplicated().any() or not dates.is_monotonic_increasing or not np.all(np.isfinite(values)) or np.any(values<=0):raise ValueError("invalid date/value")
    if not dates.equals(pd.Series(pd.date_range(dates.iloc[0],periods=len(d),freq="MS"))):raise ValueError("missing/nonmonthly period")
    return pd.Series(values,index=pd.DatetimeIndex(dates),name=SERIES)
def features(g,i):
    return [g[i-1],g[i-2],g[i-3],np.mean(g[i-3:i]),np.mean(g[i-12:i]),np.std(g[i-12:i])]
def forecasts(history):
    y=np.asarray(history,float)
    if len(y)<36 or not np.all(np.isfinite(y)) or np.any(y<=0):raise ValueError("need positive finite history of 36+ months")
    g=np.diff(np.log(y))
    X=np.array([features(g,i) for i in range(12,len(g))]);z=g[12:]
    m=make_pipeline(StandardScaler(),Ridge(alpha=10.0)).fit(X,z)
    pred=float(m.predict(np.array([features(g,len(g))]))[0])
    return {"last month":y[-1],"last year":y[-12],"recent 12-month drift":y[-1]*np.exp(np.mean(g[-12:])),"ridge growth":y[-1]*np.exp(np.clip(pred,-.5,.5))}
def rolling(s):
    rows=[]
    for i in range(36,len(s)):
        dt=s.index[i]
        if dt.year<2016:continue
        period="calibration" if dt.year<2020 else "test"
        for name,pred in forecasts(s.iloc[:i]).items():
            rows.append(dict(date=dt,period=period,model=name,actual=s.iloc[i],prediction=pred,abs_pct_error=abs(s.iloc[i]-pred)/s.iloc[i]))
    return pd.DataFrame(rows)
def summarize(s):
    d=rolling(s)
    cal=d[d.period=="calibration"];test=d[d.period=="test"].copy()
    if cal.empty or test.empty:raise ValueError("missing calibration or test")
    # Split-calibration heuristic on past log residuals; time dependence precludes iid coverage guarantee.
    scales={}
    for model,g in cal.groupby("model"):
        a=np.sort(np.abs(np.log(g.actual/g.prediction)));k=min(len(a),math.ceil((len(a)+1)*.90));scales[model]=float(a[k-1])
    test["radius"]=test.model.map(scales);test["lower"]=test.prediction*np.exp(-test.radius);test["upper"]=test.prediction*np.exp(test.radius)
    test["covered"]=test.actual.between(test.lower,test.upper)
    test["subperiod"]=np.where(test.date.dt.year<=2021,"2020-2021","2022 onward")
    rows=[]
    for period,data in [("all test",test),*list(test.groupby("subperiod"))]:
        for name,g in data.groupby("model"):
            err=g.actual-g.prediction
            rows.append(dict(period=period,model=name,n=len(g),mae=float(np.abs(err).mean()),rmse=float(np.sqrt(np.mean(err**2))),mape_pct=float(100*g.abs_pct_error.mean()),coverage=float(g.covered.mean()),mean_interval_width=float((g.upper-g.lower).mean()),calibration_n=int((cal.model==name).sum())))
    return pd.DataFrame(rows),dict(start=str(s.index.min().date()),end=str(s.index.max().date()),observations=len(s),calibration_months=int(cal.date.nunique()),test_months=int(test.date.nunique()),snapshot_sha256=SNAPSHOT_SHA)
