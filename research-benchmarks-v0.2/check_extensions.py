from pathlib import Path
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score,average_precision_score,mean_absolute_error
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
D=Path(__file__).resolve().parent/'data'
a=pd.read_csv(D/'disruption_template_holdout.csv')
assert a.groupby('window_id').split.nunique().max()==1
w=a.groupby('window_id').agg(text=('signal_text',' '.join),label=('disruption_next_7d','first'),split=('split','first'))
tr=w.split=='train'; te=w.split=='test'
m=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2),LogisticRegression(max_iter=1000,random_state=42));m.fit(w.text[tr],w.label[tr])
print('Disruption challenge',len(w),'windows; test',te.sum(),'text-only balanced accuracy',round(balanced_accuracy_score(w.label[te],m.predict(w.text[te])),4),'AP',round(average_precision_score(w.label[te],m.predict_proba(w.text[te])[:,1]),4))
print('Train/test text record overlap',len(set(a.loc[a.split=='train','signal_text'])&set(a.loc[a.split=='test','signal_text'])))
d=pd.read_csv(D/'intermittent_retail_demand.csv');tr=d.split=='train';te=d.split=='test'
features=['unit_price','target_weekday','planned_promotion','lag_1','lag_7','mean_last_7','zero_days_last_7']
m=RandomForestRegressor(n_estimators=80,min_samples_leaf=8,random_state=42,n_jobs=1);m.fit(d.loc[tr,features],d.loc[tr,'units_sold_target'])
print('Retail demand test',te.sum(),'7day-mean MAE',round(mean_absolute_error(d.loc[te,'units_sold_target'],d.loc[te,'mean_last_7']),4),'RF MAE',round(mean_absolute_error(d.loc[te,'units_sold_target'],m.predict(d.loc[te,features])),4))
r=pd.read_csv(D/'review_integrity_signals.csv');tr=r.split=='train';te=r.split=='test'; feat=['verified_booking','account_age_days','prior_review_count','reviews_last_hour','text_similarity_index']
m=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42));m.fit(r.loc[tr,feat],r.loc[tr,'synthetic_suspicious_review'])
print('Review integrity test',te.sum(),'logistic balanced accuracy',round(balanced_accuracy_score(r.loc[te,'synthetic_suspicious_review'],m.predict(r.loc[te,feat])),4),'AP',round(average_precision_score(r.loc[te,'synthetic_suspicious_review'],m.predict_proba(r.loc[te,feat])[:,1]),4))
g=pd.read_csv(D/'governance_scenario_stimuli.csv');assert g.reviewer_response_tier.isna().all() and g.adjudication_status.eq('unadjudicated').all();print('Governance stimuli',len(g),'unadjudicated; no correctness measure claimed')
