"""Chronological unit-sales benchmark with explicit observed-sales limitation."""
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from .common import load

def ingest(path,top_k=20):
    """Use an authorized local UCI Online Retail file (CSV or XLSX). Exclude customer IDs."""
    path=Path(path)
    cols=["InvoiceNo","StockCode","Quantity","InvoiceDate"]
    if path.suffix.lower()==".xlsx":
        d=pd.read_excel(path,usecols=cols)
    elif path.suffix.lower()==".csv":
        d=pd.read_csv(path,usecols=cols)
    else:raise ValueError("Use .csv or .xlsx")
    d=d.dropna(subset=cols).copy()
    d["InvoiceDate"]=pd.to_datetime(d.InvoiceDate,errors="raise",format="mixed")
    d["Quantity"]=pd.to_numeric(d.Quantity,errors="raise")
    d=d[(d.Quantity>0)&~d.InvoiceNo.astype(str).str.upper().str.startswith("C")].copy()
    d["date"]=d.InvoiceDate.dt.normalize()
    d["StockCode"]=d.StockCode.astype(str)
    if d.empty:raise ValueError("No positive observed sales")
    dates=pd.date_range(d.date.min(),d.date.max(),freq="D")
    if len(dates)<30:raise ValueError("At least 30 days required")
    n=len(dates);train_end=dates[int(.7*n)-1];val_end=dates[int(.85*n)-1]
    # Select SKUs by training-period sales only, not future popularity.
    selected=d[d.date<=train_end].groupby("StockCode").Quantity.sum().nlargest(top_k).index
    if len(selected)==0:raise ValueError("No training SKUs")
    idx=pd.MultiIndex.from_product([selected,dates],names=["sku","date"])
    panel=d[d.StockCode.isin(selected)].groupby(["StockCode","date"]).Quantity.sum()
    panel.index=panel.index.set_names(["sku","date"])
    p=panel.reindex(idx,fill_value=0).rename("observed_units").reset_index()
    p["split"]=np.where(p.date<=train_end,"train",np.where(p.date<=val_end,"validation","test"))
    p["lag1"]=p.groupby("sku").observed_units.shift(1)
    p["lag7"]=p.groupby("sku").observed_units.shift(7)
    p["mean7"]=p.groupby("sku").observed_units.transform(lambda x:x.shift(1).rolling(7).mean())
    p["day_of_week"]=p.date.dt.dayofweek
    return p.dropna().reset_index(drop=True)
def score_external(panel):
    tr=panel[panel.split=="train"];te=panel[panel.split=="test"]
    if not len(tr) or not len(te):raise ValueError("Insufficient train/test")
    feats=["lag1","lag7","mean7","day_of_week"]
    model=HistGradientBoostingRegressor(max_iter=80,min_samples_leaf=10,random_state=42).fit(tr[feats],tr.observed_units)
    y=te.observed_units
    pred={"lag1":te.lag1,"lag7":te.lag7,"mean7":te.mean7,"gradient boosting":np.maximum(0,model.predict(te[feats]))}
    return pd.DataFrame([dict(method=k,test_rows=len(te),mae=mean_absolute_error(y,v),wape=float(np.abs(y-v).sum()/y.sum()) if y.sum()>0 else None) for k,v in pred.items()])
def synthetic_demand():
    d=load("intermittent_retail_demand");tr=d[d.split=="train"];te=d[d.split=="test"];y=te.units_sold_target
    feats=["unit_price","target_weekday","planned_promotion","lag_1","lag_7","mean_last_7","zero_days_last_7"]
    model=HistGradientBoostingRegressor(max_iter=80,min_samples_leaf=20,random_state=42).fit(tr[feats],tr.units_sold_target)
    pred={"last demand":te.lag_1,"seasonal naive":te.lag_7,"7 day mean":te.mean_last_7,"gradient boosting":np.maximum(0,model.predict(te[feats]))}
    return pd.DataFrame([dict(method=k,test_rows=len(te),mae=mean_absolute_error(y,v),wape=float(np.abs(y-v).sum()/y.sum())) for k,v in pred.items()])
