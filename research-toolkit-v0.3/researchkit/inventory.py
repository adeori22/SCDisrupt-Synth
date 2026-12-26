"""Paired comparisons under synthetic cost assumptions; not actual savings."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from .common import load
FEATURES=["forecast_units","forecast_uncertainty","congestion_index","planned_promotion"]
def quantity(frame,desired):
    q=np.clip(np.ceil(np.asarray(desired)-frame.available_inventory.to_numpy()),0,frame.order_capacity.to_numpy())
    return q.astype(int)
def per_case_cost(frame,q,shortage_scale=1.0,holding_scale=1.0):
    q=np.asarray(q)
    if not np.all(np.isfinite(q)) or np.any(q<0) or np.any(q>frame.order_capacity.to_numpy()):
        raise ValueError("Order outside feasible capacity")
    delta=frame.available_inventory.to_numpy()+q-frame.realized_period_demand.to_numpy()
    shortage=np.maximum(0,-delta);excess=np.maximum(0,delta)
    cost=q*frame.purchase_cost_per_unit.to_numpy()+shortage_scale*shortage*frame.shortage_penalty_per_unit.to_numpy()+holding_scale*excess*frame.holding_penalty_per_unit.to_numpy()
    return cost,shortage,excess
def train_policies(d=None):
    d=load("inventory_decision_challenge") if d is None else d.copy()
    tr,va,te=[d[d.split==s].copy() for s in ("train","validation","test")]
    for a,b in [(tr,va),(tr,te),(va,te)]:
        if set(a.supplier_id)&set(b.supplier_id) or a.observation_date.max()>=b.observation_date.min():
            raise ValueError("Supplier groups or time periods overlap")
    k=min([0,.25,.5,.75,1,1.25,1.5],key=lambda x:per_case_cost(va,quantity(va,va.forecast_units*(1+x*va.forecast_uncertainty)))[0].mean())
    quantiles=[.1,.25,.5,.75,.9]
    models=[HistGradientBoostingRegressor(loss="quantile",quantile=q,max_iter=120,max_leaf_nodes=15,min_samples_leaf=25,random_state=42).fit(tr[FEATURES],tr.realized_period_demand) for q in quantiles]
    alpha=np.clip((te.shortage_penalty_per_unit-te.purchase_cost_per_unit)/(te.shortage_penalty_per_unit+te.holding_penalty_per_unit),0,1)
    # Enforce noncrossing by sorting predicted quantiles row-wise.
    estimates=np.sort(np.column_stack([m.predict(te[FEATURES]) for m in models]),axis=1)
    target=np.array([np.interp(a,quantiles,estimates[i]) for i,a in enumerate(alpha)])
    policies={"no order":np.zeros(len(te),int),"point forecast":quantity(te,te.forecast_units),"validation buffer":quantity(te,te.forecast_units*(1+k*te.forecast_uncertainty)),"conditional quantile":quantity(te,target)}
    return te,policies,float(k)
def compare(d=None):
    te,policies,k=train_policies(d)
    rows=[]
    for sh,ho in [(1,1),(.5,1),(2,1),(1,2)]:
        for name,q in policies.items():
            c,s,e=per_case_cost(te,q,sh,ho)
            rows.append(dict(shortage_scale=sh,holding_scale=ho,policy=name,n=len(te),mean_cost=c.mean(),stockout_rate=(s>0).mean(),mean_shortage=s.mean(),mean_excess=e.mean(),mean_order=q.mean()))
    baseline=per_case_cost(te,policies["validation buffer"])[0]
    model=per_case_cost(te,policies["conditional quantile"])[0]
    diff=baseline-model
    # Group-bootstrap supplier groups to avoid independent-case assumption.
    rng=np.random.default_rng(2026);groups=te.supplier_id.unique()
    by={g:diff[te.supplier_id.to_numpy()==g] for g in groups}
    boot=np.array([np.concatenate([by[g] for g in rng.choice(groups,len(groups),replace=True)]).mean() for _ in range(1000)])
    return pd.DataFrame(rows),dict(buffer_factor=k,mean_cost_reduction=float(diff.mean()),p025=float(np.quantile(boot,.025)),p975=float(np.quantile(boot,.975)),groups=len(groups),bootstrap_reps=len(boot))
