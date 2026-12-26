"""Diagnostic baselines on synthetic-only data; not model claims from papers."""
from pathlib import Path
import json, sys, hashlib
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, average_precision_score, roc_auc_score
from generate import audit_chain
ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
out=[]
def score(dataset,method,model,x,y,split):
    tr=split.eq('train'); te=split.eq('test')
    model.fit(x[tr],y[tr]); pred=model.predict(x[te]); score=model.predict_proba(x[te])[:,1]
    out.append(dict(dataset=dataset,method=method,train_n=int(tr.sum()),test_n=int(te.sum()),test_pos=int(y[te].sum()),accuracy=round(accuracy_score(y[te],pred),4),balanced_accuracy=round(balanced_accuracy_score(y[te],pred),4),f1=round(f1_score(y[te],pred,zero_division=0),4),average_precision=round(average_precision_score(y[te],score),4),roc_auc=round(roc_auc_score(y[te],score),4)))
def tabular(filename,label,features):
    d=pd.read_csv(D/filename)
    x=d[features]; y=d[label]; split=d.split
    cat=list(x.select_dtypes(include='object').columns); num=[c for c in x if c not in cat]
    prep=ColumnTransformer([('numeric',StandardScaler(),num),('categorical',OneHotEncoder(handle_unknown='ignore'),cat)])
    score(filename,'prior-only',DummyClassifier(strategy='prior'),x,y,split)
    score(filename,'logistic (observation-time features)',make_pipeline(prep,LogisticRegression(max_iter=2000,random_state=42)),x,y,split)
tabular('ai_operations_sla.csv','sla_breach_next_4h',['case_type','severity','queue_depth','staff_on_shift','arrivals_last_hour','prior_retries','external_dependency','age_minutes','routing_confidence'])
tabular('supply_chain_delivery_risk.csv','late_delivery',['region','product_category','planned_transit_days','inventory_cover_days','historical_on_time_rate','forecast_error_rate','port_congestion_index','alternate_supplier_available','open_order_backlog','regional_disruption_flag'])
raw=pd.read_csv(D/'scdisrupt_synth_v1.csv')
assert raw.groupby('window_id').split.nunique().max()==1 and raw.groupby('window_id').disruption_imminent.nunique().max()==1
w=raw.groupby('window_id',sort=True).agg(text=('signal_text',lambda x:' '.join(x)),mean_score=('source_signal_score','mean'),label=('disruption_imminent','first'),split=('split','first')).reset_index()
score('SCDisrupt-Synth','prior-only',DummyClassifier(strategy='prior'),w[['mean_score']],w.label,w.split)
score('SCDisrupt-Synth','text-only TF-IDF logistic',make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2),LogisticRegression(max_iter=2000,random_state=42)),w.text,w.label,w.split)
score('SCDisrupt-Synth','synthetic signal-score proxy (diagnostic only)',make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,random_state=42)),w[['mean_score']],w.label,w.split)
# Audit template overlap, removing sector/region suffix to expose repeated text patterns
raw['template']=raw.signal_text.str.replace(r'\s*Sector context:.*','',regex=True).str.strip().str.lower()
train_templates=set(raw.loc[raw.split.eq('train'),'template'])
test=raw[raw.split.eq('test')]
overlap=float(test.template.isin(train_templates).mean())
trace=pd.read_csv(D/'blockchain_traceability_events.csv',keep_default_na=False)
truth=[]; preds=[]
for _,g in trace[trace.split.eq('test')].groupby('shipment_id'):
    rows=g.sort_values('sequence').to_dict('records')
    truth.append(int(rows[0]['shipment_integrity_issue']))
    preds.append(int(audit_chain(rows)))
summary={'scdisrupt_test_template_overlap_fraction':overlap,'scdisrupt_test_record_count':len(test),'traceability_test_shipments':len(truth),'traceability_test_flagged':sum(truth),'traceability_test_audit_accuracy':float(accuracy_score(truth,preds)),'traceability_test_false_negatives':sum(t==1 and p==0 for t,p in zip(truth,preds)),'traceability_test_false_positives':sum(t==0 and p==1 for t,p in zip(truth,preds))}
pd.DataFrame(out).to_csv(ROOT/'BASELINE_RESULTS.csv',index=False)
(ROOT/'DIAGNOSTICS.json').write_text(json.dumps(summary,indent=2)+'\n')
print(pd.DataFrame(out).to_string(index=False)); print(json.dumps(summary,indent=2))
