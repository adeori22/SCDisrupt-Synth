"""Post-hoc follow-up: adaptive refitting on available history only."""
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from .mobility import features,FEATURES,block_interval
def rolling_predictions(x):
    f=features(x)
    rows=[]
    model=None;last=-1000
    for i,r in f.iterrows():
        if r.date<pd.Timestamp("2012-01-01"):continue
        hist=f.iloc[:i]
        if len(hist)<180:raise ValueError("insufficient past")
        # Refitting includes only prior observations; next-day calendar is known.
        ridge=make_pipeline(StandardScaler(),Ridge(alpha=10)).fit(hist.tail(180)[FEATURES],np.log1p(hist.tail(180).y))
        if i-last>=28:
            model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=15,min_samples_leaf=20,random_state=31).fit(hist[FEATURES],np.log1p(hist.y));last=i
        p={"yesterday":float(r.lag1),"rolling ridge 180d":float(np.maximum(0,np.expm1(ridge.predict(f.iloc[[i]][FEATURES])[0]))),"expanding boosting 28d":float(np.maximum(0,np.expm1(model.predict(f.iloc[[i]][FEATURES])[0])))}
        period="calibration" if r.date<pd.Timestamp("2012-07-01") else "test"
        for k,v in p.items():rows.append(dict(date=r.date,period=period,model=k,actual=r.y,prediction=v))
    return pd.DataFrame(rows)
def summarize(x):
    d=rolling_predictions(x);t=d[d.period=="test"];c=d[d.period=="calibration"];base=t[t.model=="yesterday"].sort_values("date")
    rows=[]
    for k,g in t.groupby("model"):
        g=g.sort_values("date");err=np.abs(g.actual.to_numpy()-g.prediction.to_numpy())
        ce=np.abs(c[c.model==k].actual-c[c.model==k].prediction);radius=float(np.quantile(ce,.9,method="higher"))
        diff=np.abs(base.actual.to_numpy()-base.prediction.to_numpy())-err;lo,hi=block_interval(diff)
        rows.append(dict(model=k,n=len(g),mae=err.mean(),wape=err.sum()/g.actual.sum(),coverage=(err<=radius).mean(),mae_reduction_vs_yesterday=diff.mean(),p025=lo,p975=hi))
    return pd.DataFrame(rows)
