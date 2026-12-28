"""Retrospective aggregate freight-decline proxy; not an incident or NLP benchmark."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import average_precision_score,roc_auc_score,brier_score_loss
def run(source,out):
    d=pd.read_csv(source,parse_dates=['date']).set_index('date')
    assert len(d)==321 and d.index.equals(pd.date_range('2000-01-01','2026-09-01',freq='MS'))
    ch=d['index'].pct_change()*100
    # Lag only (t and earlier); outcome date t+1. Latest-vintage observations, not release-time vintages.
    x=pd.DataFrame({'last_change':ch,'lag1':ch.shift(1),'lag2':ch.shift(2),'mean3':ch.rolling(3).mean(),'sd6':ch.rolling(6).std(),'yoy':d['index'].pct_change(12)*100,'outcome_change':ch.shift(-1),'outcome_date':d.index+pd.offsets.MonthBegin(1)}).dropna()
    features=['last_change','lag1','lag2','mean3','sd6','yoy']
    train=x[x.outcome_date<'2017-01-01'];test=x[x.outcome_date>='2017-01-01']
    assert train.outcome_date.max()<test.outcome_date.min()
    results=[]; preds=[]
    for cutoff in (1,2,3):
        y=(train.outcome_change<=-cutoff).astype(int); z=(test.outcome_change<=-cutoff).astype(int)
        fit=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=1000,random_state=0)).fit(train[features],y)
        p=fit.predict_proba(test[features])[:,1]
        baseline=np.full(len(z),y.mean())
        # Smoothed historical rate; only known past outcomes at origin.
        prior=(x.outcome_change<=-cutoff).astype(int).shift(1).rolling(24,min_periods=24).sum()
        rolling=((prior.loc[test.index]+1)/26).to_numpy()
        for name,score in [('training_prevalence',baseline),('rolling_24_month_rate',rolling),('fixed_logistic',p)]:
            results.append(dict(threshold_percent=cutoff,model=name,train_n=len(y),train_events=int(y.sum()),test_n=len(z),test_events=int(z.sum()),average_precision=round(average_precision_score(z,score),6),roc_auc=round(roc_auc_score(z,score),6),brier=round(brier_score_loss(z,score),6)))
            for date,actual,prob in zip(test.outcome_date,z,score):preds.append(dict(threshold_percent=cutoff,model=name,outcome_date=str(date.date()),actual=int(actual),score=round(float(prob),10)))
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(results).to_csv(out/'freight_metrics.csv',index=False)
    pd.DataFrame(preds).to_csv(out/'freight_predictions.csv',index=False)
    (out/'freight_metadata.json').write_text(json.dumps({'source':'https://fred.stlouisfed.org/data/TSIFRGHT','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'observations':len(d),'source_update':'2026-12-01','retrieved':'2026-12-28','train_last_outcome':str(train.outcome_date.max().date()),'test_first_outcome':str(test.outcome_date.min().date()),'test_last_outcome':str(test.outcome_date.max().date()),'primary_threshold_percent':2,'sensitivity_thresholds':[1,3],'features':features},indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',type=Path,default=Path('freight_snapshot.csv'));a.add_argument('--out',type=Path,default=Path('results'));v=a.parse_args();run(v.source,v.out)
