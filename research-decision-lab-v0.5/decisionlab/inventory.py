"""Empirical scenarios and cost-robust orders; synthetic benchmark only."""
import numpy as np
import pandas as pd
REGIMES=(.5,1.,2.)
def fit(train):
    if not train.split.eq("train").all():raise ValueError("training rows only")
    f=train.forecast_units.to_numpy(float);u=train.forecast_uncertainty.to_numpy(float)
    if np.any(f<=0) or not np.all(np.isfinite(f)) or not np.all(np.isfinite(u)):raise ValueError("invalid forecast")
    errors=(train.realized_period_demand.to_numpy()-f)/f
    cuts=np.quantile(u,[1/3,2/3])
    bins=np.searchsorted(cuts,u)
    # deterministic equal-probability quantile scenarios rather than random sampling.
    quantiles=np.linspace(.025,.975,39)
    return cuts,[np.quantile(errors[bins==i],quantiles) for i in range(3)]
def scenarios(row,model):
    cuts,residuals=model
    k=np.searchsorted(cuts,row.forecast_uncertainty)
    return np.maximum(0,np.rint(row.forecast_units*(1+residuals[k])))
def costs(row,orders,demands,shortage_scale=1.):
    q=np.asarray(orders,dtype=float);d=np.asarray(demands,dtype=float)
    if q.ndim!=1 or d.ndim!=1 or not np.all(np.isfinite(q)) or not np.all(np.isfinite(d)) or np.any(q<0) or np.any(q>row.order_capacity) or np.any(d<0):raise ValueError("invalid order/demand")
    delta=row.available_inventory+q[:,None]-d[None,:]
    return q[:,None]*row.purchase_cost_per_unit+shortage_scale*np.maximum(-delta,0)*row.shortage_penalty_per_unit+np.maximum(delta,0)*row.holding_penalty_per_unit
def recommend(row,model):
    q=np.arange(int(row.order_capacity)+1)
    d=scenarios(row,model)
    e=np.array([costs(row,q,d,s).mean(axis=1) for s in REGIMES])
    fixed=int(q[np.argmin(e[1])])
    # Normalized regret avoids one high-cost regime dominating merely because of scale.
    regret=(e-e.min(axis=1)[:,None])/np.maximum(e.min(axis=1)[:,None],1.)
    robust=int(q[np.argmin(regret.max(axis=0))])
    return fixed,robust
def experiment(d):
    tr=d[d.split=="train"];va=d[d.split=="validation"];te=d[d.split=="test"]
    for a,b in ((tr,va),(tr,te),(va,te)):
        if set(a.supplier_id)&set(b.supplier_id) or a.observation_date.max()>=b.observation_date.min():raise ValueError("leakage")
    model=fit(tr)
    # Baseline buffer tuned exclusively on validation at nominal costs.
    candidates=[0,.25,.5,.75,1.,1.25,1.5]
    def buffer(row,k):return int(np.clip(np.ceil(row.forecast_units*(1+k*row.forecast_uncertainty)-row.available_inventory),0,row.order_capacity))
    def total(row,q,s):return float(costs(row,[q],[row.realized_period_demand],s)[0,0])
    k=min(candidates,key=lambda k:sum(total(r,buffer(r,k),1) for r in va.itertuples()))
    out=[]
    for r in te.itertuples():
        fixed,robust=recommend(r,model)
        policies={"point forecast":buffer(r,0),"validation buffer":buffer(r,k),"empirical expected cost":fixed,"minimax normalized regret":robust}
        for s in REGIMES:
            oracle=min(total(r,q,s) for q in range(int(r.order_capacity)+1))
            for name,q in policies.items():
                c=total(r,q,s);out.append(dict(group=r.supplier_id,scenario=s,policy=name,cost=c,regret=c-oracle,shortage=max(0,r.realized_period_demand-r.available_inventory-q),order=q))
    x=pd.DataFrame(out)
    agg=x.groupby(["scenario","policy"]).agg(n=("cost","size"),mean_cost=("cost","mean"),mean_oracle_regret=("regret","mean"),mean_shortage=("shortage","mean"),mean_order=("order","mean")).reset_index()
    # Paired group bootstrap for robust vs empirical at each regime.
    rng=np.random.default_rng(89);intervals=[]
    for s in REGIMES:
        p=x[x.scenario==s].pivot_table(index="group",columns="policy",values="cost",aggfunc="sum")
        count=x[(x.scenario==s)&(x.policy=="empirical expected cost")].groupby("group").size().reindex(p.index).to_numpy()
        diff=(p["empirical expected cost"]-p["minimax normalized regret"]).to_numpy()
        idx=rng.integers(0,len(diff),(2000,len(diff)))
        boot=diff[idx].sum(axis=1)/count[idx].sum(axis=1)
        intervals.append(dict(scenario=s,cost_reduction=diff.sum()/count.sum(),p025=np.quantile(boot,.025),p975=np.quantile(boot,.975),groups=len(diff)))
    return agg,pd.DataFrame(intervals)
