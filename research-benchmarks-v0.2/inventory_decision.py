"""Synthetic single-period inventory decision challenge; not a production model."""
from pathlib import Path
import csv, datetime, random, math
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
def generate():
    rng=random.Random(2026122609)
    rows=[]
    for i in range(2400):
        split='train' if i<1440 else 'validation' if i<1920 else 'test'
        # Supplier groups disjoint; calendar time also disjoint. Test congestion shifts upward.
        group={'train':0,'validation':40,'test':60}[split]
        supplier=group+rng.randrange(40 if split=='train' else 20)
        forecast=rng.randint(8,100)
        uncertainty=rng.uniform(.08,.55)
        congestion=rng.betavariate(2,5) if split!='test' else rng.betavariate(3,3)
        promo=rng.randrange(2)
        stock=rng.randint(0,110); capacity=rng.randint(10,75)
        shortage_cost=rng.choice([3,5,8,12]); holding_cost=rng.choice([1,2,3]); unit_cost=rng.choice([1,2])
        # Conditional demand-generating process uses observable drivers plus random noise.
        demand=max(0,round(rng.gauss(forecast*(1+.2*promo+.35*congestion),max(2,forecast*uncertainty))))
        rows.append(dict(scenario_id=f'INV-{i:05}',observation_date=(datetime.date(2025,1,1)+datetime.timedelta(days=i//12)).isoformat(),
            supplier_id=f'GROUP-{supplier:02}',forecast_units=forecast,forecast_uncertainty=round(uncertainty,4),
            congestion_index=round(congestion,4),planned_promotion=promo,available_inventory=stock,
            order_capacity=capacity,shortage_penalty_per_unit=shortage_cost,holding_penalty_per_unit=holding_cost,
            purchase_cost_per_unit=unit_cost,realized_period_demand=demand,split=split))
    with (D/'inventory_decision_challenge.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def evaluate():
    d=pd.read_csv(D/'inventory_decision_challenge.csv')
    features=['forecast_units','forecast_uncertainty','congestion_index','planned_promotion']
    tr=d[d.split=='train']; va=d[d.split=='validation']; te=d[d.split=='test']
    assert not set(tr.supplier_id)&set(te.supplier_id)
    assert tr.observation_date.max()<va.observation_date.min()<=va.observation_date.max()<te.observation_date.min()
    def qty(frame,desired): return np.minimum(frame.order_capacity,np.maximum(0,np.ceil(desired-frame.available_inventory))).astype(int)
    def evaluate_policy(frame,q):
        delta=frame.available_inventory+q-frame.realized_period_demand
        return dict(mean_cost=float(np.mean(q*frame.purchase_cost_per_unit+np.maximum(0,delta)*frame.holding_penalty_per_unit+np.maximum(0,-delta)*frame.shortage_penalty_per_unit)),
                    mean_short_units=float(np.mean(np.maximum(0,-delta))),mean_excess_units=float(np.mean(np.maximum(0,delta))),stockout_rate=float(np.mean(delta<0)),mean_order_units=float(np.mean(q)))
    # Tune only on validation; test is not used for choosing safety factor.
    grid=[0,.25,.5,.75,1,1.25,1.5]
    factor=min(grid,key=lambda k:evaluate_policy(va,qty(va,va.forecast_units*(1+k*va.forecast_uncertainty)))['mean_cost'])
    # Approximate decision quantile depends on scenario-specific costs; choose from trained quantile grid.
    quantiles=[.1,.25,.5,.75,.9]
    fitted=[]
    for q in quantiles:
        m=HistGradientBoostingRegressor(loss='quantile',quantile=q,max_iter=120,max_leaf_nodes=15,min_samples_leaf=25,random_state=42)
        m.fit(tr[features],tr.realized_period_demand); fitted.append(m)
    def model_target(frame):
        # Newsvendor critical fractile accounting for marginal purchase cost, clipped to [0,1].
        alpha=np.clip((frame.shortage_penalty_per_unit-frame.purchase_cost_per_unit)/(frame.shortage_penalty_per_unit+frame.holding_penalty_per_unit),0,1)
        estimates=np.sort(np.column_stack([m.predict(frame[features]) for m in fitted]),axis=1)
        return np.array([np.interp(a,quantiles,estimates[i]) for i,a in enumerate(alpha)])
    records=[]
    for name,q in [
        ('no order',np.zeros(len(te),dtype=int)),
        ('point forecast',qty(te,te.forecast_units)),
        ('validation-tuned buffer',qty(te,te.forecast_units*(1+factor*te.forecast_uncertainty))),
        ('conditional quantile model',qty(te,model_target(te))),
        ('perfect hindsight lower bound',qty(te,np.where(te.shortage_penalty_per_unit>te.purchase_cost_per_unit,te.realized_period_demand,te.available_inventory)))]:
        records.append(dict(policy=name,test_n=len(te),**evaluate_policy(te,q)))
    pd.DataFrame(records).to_csv(ROOT/'INVENTORY_RESULTS.csv',index=False,float_format='%.6f')
    (ROOT/'INVENTORY_PROTOCOL.txt').write_text(f'Validation-selected buffer factor: {factor}\nTraining=1440, validation=480, test=480. Disjoint supplier groups and date periods. Test congestion intentionally shifted. All monetary values are fictional cost units. Hindsight is non-deployable.\n')
    print(pd.DataFrame(records).to_string(index=False))
if __name__=='__main__':
    generate(); evaluate()
